# RPM spec for Shotrover (Rocky Linux 9 / RHEL 9 and compatible).
#
# Source tarball (from the project root, after ./build.sh):
#   ver=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' shotrover.py)
#   git archive --format=tar.gz --prefix=shotrover-${ver}/ -o shotrover-${ver}.tar.gz HEAD
#   # uncommitted packaging: tar the working tree instead of git archive
#
# Build:
#   rpmbuild -ba packaging/shotrover.spec
#   mock -r rocky-9-x86_64 shotrover-${ver}-1*.src.rpm

Name:           shotrover
Version:        1.2.2
Release:        1%{?dist}
Summary:        Fast file manager with VFX, 3D, and media previews

License:        PolyForm-Noncommercial-1.0.0
URL:            https://github.com/KCArrow/shotrover
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3
BuildRequires:  python3-gobject
BuildRequires:  python3-numpy
BuildRequires:  desktop-file-utils
BuildRequires:  tar
BuildRequires:  zip

Requires:       python3 >= 3.9
Requires:       python3-gobject
Requires:       gtk3
Requires:       hicolor-icon-theme

# Optional extras the app detects at runtime (Preferences → Optional).
Recommends:     python3-numpy
Recommends:     gtksourceview4
Recommends:     poppler-utils
Recommends:     ImageMagick
Recommends:     ffmpeg-free
Recommends:     gstreamer1
Recommends:     gstreamer1-plugins-base
Recommends:     gstreamer1-plugins-good
Recommends:     gstreamer1-plugins-good-gtk
Recommends:     udisks2
Recommends:     libsecret
Recommends:     OpenImageIO-utils

%description
Shotrover is a GTK 3 file manager with an Explorer-style layout. It previews
formats other browsers show as a generic icon: EXR, PSD, video, 3D models, VDB
volumes, and Maya, Blender, Unreal, and Unity scenes. Core features need only
Python 3.9+, PyGObject, and GTK 3; extra formats use optional tools found at
runtime.

%prep
%setup -q

%build
# shotrover.py is generated from src/; rebuild and refuse a stale committed copy.
cp -a shotrover.py shotrover.py.committed
./build.sh
cmp shotrover.py shotrover.py.committed

%install
# Keep the interpreter path explicit so the RPM dependency generator sees python3.
sed -i '1s|^#!.*|#!/usr/bin/python3|' shotrover.py
install -D -m 0755 shotrover.py %{buildroot}%{_bindir}/%{name}

desktop-file-install \
    --dir=%{buildroot}%{_datadir}/applications \
    packaging/%{name}.desktop

install -D -m 0644 packaging/%{name}.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg

%check
desktop-file-validate packaging/%{name}.desktop
python3 -m py_compile shotrover.py
# Headless self-test: real GLib/Gio, GTK stubbed. Needs a writable HOME.
HOME=%{_tmppath}/%{name}-check-%{version}-%{release}
mkdir -p "$HOME"
export HOME
python3 tests/headless.py --selftest

%post
/bin/touch --no-create %{_datadir}/icons/hicolor &>/dev/null || :

%postun
if [ $1 -eq 0 ] ; then
    /bin/touch --no-create %{_datadir}/icons/hicolor &>/dev/null
    gtk-update-icon-cache -q %{_datadir}/icons/hicolor &>/dev/null || :
fi

%posttrans
gtk-update-icon-cache -q %{_datadir}/icons/hicolor &>/dev/null || :

%files
%license LICENSE
%doc README.md CHANGELOG.md COMMERCIAL-LICENSE.md CONTRIBUTING.md
%doc docs/ARCHITECTURE.md docs/TESTING.md docs/TROUBLESHOOTING.md
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg

%changelog
* Thu Dec 24 2026 Shotrover packagers <https://github.com/KCArrow/shotrover> - 1.2.2-1
- Initial RPM packaging for Rocky Linux 9
