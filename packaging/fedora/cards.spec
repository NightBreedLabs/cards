# Package the upstream Git snapshot represented by this checkout.
%global commit e1a01bfbc3804d4713a855a9b79b4b95743660e2
%global shortcommit %{lua:print(rpm.expand("%{commit}"):sub(1, 7))}
%global commitdate 20261116

Name:           cards
Version:        0
Release:        1.%{commitdate}git%{shortcommit}%{?dist}
Summary:        Klondike solitaire in four card series
License:        MIT
URL:            https://github.com/omacom/cards
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake >= 3.21
BuildRequires:  cmake-rpm-macros
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  desktop-file-utils
BuildRequires:  dbus-daemon

# Qt loads QML modules, the SVG icon engine, and Wayland support at runtime.
Requires:       qt6-qtdeclarative%{?_isa}
Requires:       qt6-qtsvg%{?_isa}
Requires:       qt6-qtwayland%{?_isa}
Requires:       hicolor-icon-theme

%description
Cards is a Qt Quick Klondike solitaire game with draw-three play,
four card series, keyboard and mouse controls, and automatic saves.

%prep
%autosetup -n %{name}-%{commit}

%build
%cmake
%cmake_build

%install
%cmake_install
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
install -Dpm0644 README.md %{buildroot}%{_pkgdocdir}/README.md
install -Dpm0644 -t %{buildroot}%{_pkgdocdir}/share/screenshots share/screenshots/*.png

%check
# CTest selects Qt's offscreen platform for the suite.
export LC_ALL=C.UTF-8
dbus-run-session -- %ctest --output-on-failure --no-tests=error

%files
%license %{_defaultlicensedir}/%{name}/
%doc %{_pkgdocdir}/
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg

%changelog
* Fri Dec 04 2026 NightBreedLabs - 0-1.20261116gite1a01bf
- Package the Cards Git snapshot for Fedora.
