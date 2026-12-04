# Cards on Fedora and Bazzite

- Use the RPM on Fedora Workstation or another mutable Fedora desktop. On Bazzite, build and install the RPM in a Fedora Distrobox, or use the per-user install below.
- Run the build commands from the Cards checkout as a regular user. The tests check file permissions, so build and test without `sudo`.

## Fedora RPM

- Install the build tools and dependencies in Fedora. On Bazzite, run this inside the Fedora box.

  ```bash
  sudo dnf install git rpm-build redhat-rpm-config cmake cmake-rpm-macros gcc-c++ make \
    qt6-qtbase-devel qt6-qtdeclarative-devel desktop-file-utils dbus-daemon
  ```

- Create a fresh RPM build directory and archive the commit pinned by the spec. Update the commit in this command when updating the spec's source pin.

  ```bash
  commit=e1a01bfbc3804d4713a855a9b79b4b95743660e2
  rpm_topdir=$(mktemp -d "$HOME/cards-rpm.XXXXXX")
  mkdir -p "$rpm_topdir/SOURCES"
  git archive --format=tar.gz --prefix="cards-$commit/" \
    --output="$rpm_topdir/SOURCES/cards-$commit.tar.gz" "$commit"
  rpmbuild -ba --define "_topdir $rpm_topdir" packaging/fedora/cards.spec
  ```

- Install the application RPM from the same shell. The source RPM is in `$rpm_topdir/SRPMS`.

  ```bash
  sudo dnf install "$rpm_topdir"/RPMS/*/cards-[0-9]*.rpm
  rpm -ql cards
  cards deal 42 --json
  cards open
  ```

- Start **Cards** from the desktop's Games menu. Remove the RPM with `sudo dnf remove cards`.

## Bazzite with Distrobox

- From the Bazzite host, create a Fedora box using the host's Fedora release. Use a checkout under your home directory so it is visible inside the box.

  ```bash
  fedora_release=$(. /etc/os-release; printf '%s\n' "$VERSION_ID")
  distrobox create --name cards-fedora --image "registry.fedoraproject.org/fedora:$fedora_release"
  distrobox enter cards-fedora
  ```

- Inside the box, go to the checkout and follow the [Fedora RPM](#fedora-rpm) steps. Export its launcher from inside the box after installation.

  ```bash
  distrobox-export --app /usr/share/applications/cards.desktop
  ```

- On the host, open **Cards** from the application menu (the entry may include the box name) or run `distrobox enter cards-fedora -- cards open`.
- To uninstall, run `distrobox-export --app /usr/share/applications/cards.desktop --delete` inside the box before `sudo dnf remove cards`. See the [Bazzite Distrobox guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Distrobox/).

## Bazzite per-user install

- For a native launch from `~/.local`, check that the Bazzite host has the Qt runtime packages below. Compare the Qt versions on the host and inside the box after installing the build dependencies. Use the Distrobox RPM path if the host is missing a runtime package or has older Qt libraries.

  ```bash
  rpm -q qt6-qtbase qt6-qtbase-gui qt6-qtdeclarative
  ```

  On the host, also check `rpm -q qt6-qtsvg qt6-qtwayland`.

- With the Fedora box from above and the build dependencies from the first Fedora RPM step installed, run these commands inside the box from the checkout in your shared home. This builds the current working tree and installs the binary, launcher, icon, and license in your home directory.

  ```bash
  LC_ALL=C.UTF-8 dbus-run-session -- bin/test
  cmake --install build --prefix "$HOME/.local"
  desktop-file-edit --set-key=Exec --set-value="\"$HOME/.local/bin/cards\" open" \
    "$HOME/.local/share/applications/cards.desktop"
  ```

- Back on the host, run `"$HOME/.local/bin/cards" deal 42 --json` and `"$HOME/.local/bin/cards" open` to check the native launch. You can also open **Cards** from the application menu.
- To remove the per-user install, delete `~/.local/bin/cards`, `~/.local/share/applications/cards.desktop`, `~/.local/share/icons/hicolor/scalable/apps/cards.svg`, and `~/.local/share/licenses/cards/LICENSE`. The game save lives at `${XDG_DATA_HOME:-$HOME/.local/share}/cards/game.json`.
