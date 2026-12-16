# TOH Battery Chonk phone package: toh-chonkd (pack reader, started by symbiosis while the chonk is attached), the
# Chonk app (pure QML) and the optional Patchmanager patch "Chonk in status bar". Built by ../build-rpm.sh from a
# prebuilt static Go binary.
%global debug_package %{nil}
%global _build_id_links none
%global __os_install_post %{nil}
%define patchname toh-chonk-statusbar
%define patchdir /usr/share/patchmanager/patches/%{patchname}

Name:       toh-chonk
Version:    %{tc_version}
Release:    1
Summary:    Chonk: pack level of the TOH Battery Chonk
License:    BSD-3-Clause
Requires:   symbiosis
Requires:   libsailfishapp-launcher
Requires:   nemo-qml-plugin-dbus-qt5

%description
Phone side of the TOH Battery Chonk (18650 back pack):
- toh-chonkd: reads the pack voltage and level every minute while the chonk is attached (symbiosis starts and
  stops it) and publishes it on the session D-Bus as io.github.lorenz_graf.TohChonk
- Chonk app with cover
- Patchmanager patch "Chonk in status bar" (optional: activate it in Patchmanager)
- symbiosis config for the chonk (0002/0004)

%pre
export NO_PM_PRELOAD=1
if [ -x /usr/sbin/patchmanager ] && [ -d %{patchdir} ]; then
    /usr/sbin/patchmanager -u %{patchname} >/dev/null 2>&1 || :
fi
exit 0

%preun
export NO_PM_PRELOAD=1
if [ "$1" -eq 0 ]; then
    if [ -x /usr/sbin/patchmanager ]; then
        /usr/sbin/patchmanager -u %{patchname} >/dev/null 2>&1 || :
    fi
    p=$(pidof toh-chonkd) && kill $p || :
fi
exit 0

%prep

%build

%install
S=%{_sourcedir}
install -D -m 0755 $S/toh-chonkd %{buildroot}/usr/libexec/toh-chonk/toh-chonkd
install -D -m 0644 $S/toh-chonk.yaml %{buildroot}/usr/share/tohd-1/tohs/0002/0004/toh-chonk.yaml
install -D -m 0644 $S/toh-chonkd.service %{buildroot}/usr/lib/systemd/user/toh-chonkd.service
install -D -m 0644 $S/toh-chonk.qml %{buildroot}/usr/share/toh-chonk/qml/toh-chonk.qml
install -D -m 0644 $S/toh-chonk.desktop %{buildroot}/usr/share/applications/toh-chonk.desktop
for s in 86 108 128 172; do
  install -D -m 0644 $S/icons/${s}x${s}/toh-chonk.png %{buildroot}/usr/share/icons/hicolor/${s}x${s}/apps/toh-chonk.png
done
install -D -m 0644 $S/patch.json %{buildroot}%{patchdir}/patch.json
install -D -m 0644 $S/unified_diff.patch %{buildroot}%{patchdir}/unified_diff.patch

%post
# A toh-chonkd still running from the previous version keeps its deleted binary, and symbiosis refuses deleted
# executables. Kill it: systemd restarts it (Restart=always) with the new one.
p=$(pidof toh-chonkd) && kill $p || :
# symbiosis reads the config on attach: take the chonk off and put it back on after the first install
exit 0

%files
%dir /usr/libexec/toh-chonk
/usr/libexec/toh-chonk/toh-chonkd
%dir /usr/share/tohd-1/tohs/0002
%dir /usr/share/tohd-1/tohs/0002/0004
/usr/share/tohd-1/tohs/0002/0004/toh-chonk.yaml
/usr/lib/systemd/user/toh-chonkd.service
%dir /usr/share/toh-chonk
%dir /usr/share/toh-chonk/qml
/usr/share/toh-chonk/qml/toh-chonk.qml
/usr/share/applications/toh-chonk.desktop
/usr/share/icons/hicolor/86x86/apps/toh-chonk.png
/usr/share/icons/hicolor/108x108/apps/toh-chonk.png
/usr/share/icons/hicolor/128x128/apps/toh-chonk.png
/usr/share/icons/hicolor/172x172/apps/toh-chonk.png
%dir %{patchdir}
%{patchdir}/patch.json
%{patchdir}/unified_diff.patch
