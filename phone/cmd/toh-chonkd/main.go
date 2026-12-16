// toh-chonkd: reads the TOH Battery Chonk's pack level (I2C 0x42) and publishes it on the session D-Bus.
// symbiosis starts it as a user unit when the chonk is attached and stops it when it is taken off (user-unit: in
// toh-chonk.yaml), so the service only exists while the chonk is on the phone.
//
// Every borrow of the bus switches the chonk's 5 V on (PO false), which boots its RP2040; the firmware returns
// 0 mV until its first reading has settled, so a read polls for up to a few seconds.
//
// Interface io.github.lorenz_graf.TohChonk at /io/github/lorenz_graf/TohChonk:
//
//	State() -> s     JSON {ok, mv, percent, button, time, error}: the last reading (time = unix seconds)
//	Refresh()        reads again now (the result comes with the signal)
//	signal reading(s json)   after every read
//
// CLI for testing: toh-chonkd read   (one reading, printed as JSON)
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sync"
	"time"

	"github.com/godbus/dbus/v5"
	"github.com/godbus/dbus/v5/introspect"

	"toh-chonk/internal/tohbus"
)

const (
	busName  = "io.github.lorenz_graf.TohChonk"
	objPath  = "/io/github/lorenz_graf/TohChonk"
	iface    = busName
	addr     = 0x42
	interval = time.Minute
	// a reading younger than this is reused when the display turns on
	fresh = 30 * time.Second
)

type State struct {
	OK      bool   `json:"ok"`
	MV      int    `json:"mv"`
	Percent int    `json:"percent"`
	Button  bool   `json:"button"`
	Time    int64  `json:"time"`
	Error   string `json:"error"`
}

// read borrows the bus, waits for the RP2040 to boot and its reading to settle, and returns the bus.
func read(sys *dbus.Conn) State {
	st := State{Time: time.Now().Unix()}
	fd, release, err := tohbus.Borrow(sys)
	if err != nil {
		st.Error = err.Error()
		return st
	}
	defer release()
	time.Sleep(150 * time.Millisecond) // RP2040 boot; it doesn't answer before ~100 ms
	deadline := time.Now().Add(3 * time.Second)
	for {
		b, err := tohbus.Xfer(fd, addr, []byte{0x00}, 10) // pointer 0x00 takes a fresh snapshot of 0x06-0x09
		switch {
		case err != nil:
			st.Error = err.Error()
		case string(b[0:4]) != "CHNK":
			st.Error = fmt.Sprintf("not the chonk firmware at 0x%02x (magic % x)", addr, b[0:4])
		default:
			mv := int(b[6]) | int(b[7])<<8
			if mv > 0 {
				st = State{OK: true, MV: mv, Percent: int(b[8]), Button: b[9]&1 != 0, Time: time.Now().Unix()}
				return st
			}
			st.Error = "no reading yet"
		}
		if time.Now().After(deadline) {
			st.Time = time.Now().Unix()
			return st
		}
		time.Sleep(100 * time.Millisecond)
	}
}

type service struct {
	mu      sync.Mutex
	state   State
	refresh chan struct{}
}

func (s *service) State() (string, *dbus.Error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	b, _ := json.Marshal(s.state)
	return string(b), nil
}

func (s *service) Refresh() *dbus.Error {
	select {
	case s.refresh <- struct{}{}:
	default: // a read is already queued
	}
	return nil
}

func main() {
	sys, err := dbus.ConnectSystemBus()
	if err != nil {
		fmt.Fprintln(os.Stderr, "system bus:", err)
		os.Exit(1)
	}
	if len(os.Args) > 1 {
		if os.Args[1] != "read" {
			fmt.Fprintln(os.Stderr, "usage: toh-chonkd [read]")
			os.Exit(2)
		}
		b, _ := json.Marshal(read(sys))
		fmt.Println(string(b))
		return
	}

	ses, err := dbus.ConnectSessionBus()
	if err != nil {
		fmt.Fprintln(os.Stderr, "session bus:", err)
		os.Exit(1)
	}
	s := &service{refresh: make(chan struct{}, 1)}
	ses.Export(s, objPath, iface)
	node := &introspect.Node{Name: objPath, Interfaces: []introspect.Interface{introspect.IntrospectData, {
		Name:    iface,
		Methods: introspect.Methods(s),
		Signals: []introspect.Signal{{Name: "reading", Args: []introspect.Arg{{Type: "s"}}}},
	}}}
	ses.Export(introspect.NewIntrospectable(node), objPath, "org.freedesktop.DBus.Introspectable")
	if reply, err := ses.RequestName(busName, dbus.NameFlagDoNotQueue); err != nil || reply != dbus.RequestNameReplyPrimaryOwner {
		fmt.Fprintln(os.Stderr, "bus name taken:", err)
		os.Exit(1)
	}

	// read again when the display turns on and the last reading is old (timers stand still while suspended)
	if err := sys.AddMatchSignal(dbus.WithMatchInterface("com.nokia.mce.signal"), dbus.WithMatchMember("display_status_ind")); err == nil {
		ch := make(chan *dbus.Signal, 8)
		sys.Signal(ch)
		go func() {
			for sig := range ch {
				if sig.Name != "com.nokia.mce.signal.display_status_ind" || len(sig.Body) == 0 || sig.Body[0] != "on" {
					continue
				}
				s.mu.Lock()
				old := time.Since(time.Unix(s.state.Time, 0)) > fresh
				s.mu.Unlock()
				if old {
					s.Refresh()
				}
			}
		}()
	}

	tick := time.NewTicker(interval)
	for {
		st := read(sys)
		s.mu.Lock()
		s.state = st
		s.mu.Unlock()
		b, _ := json.Marshal(st)
		ses.Emit(objPath, iface+".reading", string(b))
		select {
		case <-tick.C:
		case <-s.refresh:
			tick.Reset(interval)
		}
	}
}
