# Restore RBot on a new machine

Use Ubuntu 26.04 x86-64 with systemd. The player needs GLIBC_2.43. Ubuntu 24.04 alone failed the binary check. No LFS or external downloads are needed for the packaged RBot runtime after cloning. A source build still needs the upstream checkout and build packages.

## Verify before installation

From the repository root, use Python 3.12 or newer without optimisation. Allow at least 2 GB free for the checkout, staging and first start. The files.json manifest stores SHA-256, numeric mode and a packed flag. Large files are stored by digest in ordered gzip parts. The installer refuses an existing staging directory.

    python3 verify.py
    python3 recovery/results.py
    python3 -B engine/live/check_t6.py
    python3 -B recovery/smoke.py
    python3 recovery/restore.py /tmp/rbot-stage

For an isolated smoke test, build with docker build -t rbot-check recovery and run docker run --rm --network none -v "$PWD:/repo:ro" rbot-check. The smoke test uses a disposable path, creates the map profiles, exercises synthetic host and join events with the live T6 engine, checks the saved champion separately and starts binaries with --version. It never opens a lobby.

## Website and archive settings

The staging command also checks public-site.json and the public-site.part files. It puts the main site under srv/wz2100/releases/website-googleplay-20261207T215501Z/public and the bot UI and supplemental assets under srv/wz2100/public. Use both directories. The Caddy site blocks are in etc/caddy/wz2100.uk.caddy. Review imports, authentication and DNS before enabling the site. The Android distribution payloads are separate. [Download checksums](android-downloads.json) list all 11 public binary files and sizes. The version 0.99.205 APK matches the Warzone-2100-Android-0.99.205.apk release asset from the owner’s wz-android repository. The other payloads require separate copies. No private key or account database is included.

Restore private settings outside Git. Configure WZ_EXCLUDED_IP for Caddy traffic filtering, WZ_REPLAY_STORAGE_HOST for the rbbox and rbfetch units and WZ_SOURCEFORGE_ACCOUNT for the optional mirroring service. Restore the corresponding authorised keys, known hosts and Caddy user files privately. The archive uses 768 MiB and its 4D view ceiling is 96 MiB. Review service users, state directories and secrets before installation. The following RBot commands predate the website and statistics services and only cover the RBot stack. Never copy the entire set of units over a live host.

## Clean installation only

Review the staged files before copying. Run these commands as root on a fresh machine only. Keep networking restricted until authentication, hosting preferences and storage are checked. If recovering old results, first follow the data section below.

    apt-get update
    apt-get install -y python3 curl openssh-client ca-certificates caddy e2fsprogs libcurl3t64-gnutls libsodium23 libsqlite3-0 libfribidi0 libfreetype6 libatomic1 libxkbcommon0 libdrm2 libglib2.0-0t64 libstdc++6 libpng16-16t64
    set -eu
    S=/tmp/rbot-stage
    useradd --system --user-group --home-dir /var/lib/opa-3v3 --shell /usr/sbin/nologin opa-3v3
    cp -a "$S/opt/." /opt/
    cp -a "$S/srv/." /srv/
    cp -a "$S/etc/systemd/system/." /etc/systemd/system/
    cp "$S/etc/caddy/wz-lobby.caddy" /etc/caddy/
    systemctl daemon-reload
    test ! -e /var/lib/rblab.img
    test ! -e /var/lib/rbarchive.img
    truncate -s 128M /var/lib/rblab.img
    truncate -s 768M /var/lib/rbarchive.img
    chmod 600 /var/lib/rblab.img /var/lib/rbarchive.img
    mkfs.ext4 -q -F /var/lib/rblab.img
    mkfs.ext4 -q -F /var/lib/rbarchive.img
    systemctl start var-lib-rblab.mount var-lib-rbarchive.mount
    mountpoint /var/lib/rblab
    mountpoint /var/lib/rbarchive
    install -d -o opa-3v3 -g opa-3v3 -m 700 /var/lib/opa-3v3 /var/lib/rblab /var/lib/opa-3v3/2181/rbot /var/lib/opa-3v3/2182/rbot
    install -d -o opa-3v3 -g opa-3v3 -m 755 /var/lib/rbarchive /var/lib/rbarchive/public /var/lib/rbarchive/listed
    runuser -u opa-3v3 -- python3 -B - < recovery/hosting_off.py

Always run hosting_off.py with the manager stopped after restoring a database and before first startup. The historical schema enables OPA by default. This helper sets RBot disabled and preserves match rows. The service dependencies mount both volumes automatically.

## Web and services

Create a fresh bcrypt user with caddy hash-password interactively. Store one username and hash per line in /etc/caddy/wz-lobby.users with root ownership, caddy group and mode 0640. Never put this file in Git. Use this standalone Caddy site block or merge its import into the appropriate existing domain. Never expose the entire archive or staging directory.

    wz2100.uk {
        import /etc/caddy/wz-lobby.caddy
        handle /assets/* {
            root * /srv/wz2100/public
            file_server
        }
    }

Check DNS, TLS and firewall settings. Only expose the web ports and required game ports 2181 and 2182. Keep pilot and archive fallback ports local. Provision /etc/rbot-pilot/key as a fresh private random token, mode 0600, shared with the authorised PC pilot. Omit the pilot service if unused.

    caddy validate --config /etc/caddy/Caddyfile
    systemctl enable --now opa-3v3.service
    systemctl start rbarchive.service
    systemctl enable --now rbarchive.timer rbarchive.path rb4.timer
    systemctl reload caddy
    systemctl enable --now rbot-pilot.service

Confirm /lobby requires authentication, both rooms are off, /bot and /bot/results.json load, and the service logs have no errors. Check the 3h timeout with systemctl cat rb4.service. Use a known qualifying match to check /bot/watch?game=ID, the download, Cinema, research artwork, audio and archive fallback before reopening hosting.

## Private data and Hetzner

This snapshot restores the application and the T6 checkpoint 016 starting policy. Leave rbot-eval.timer and rbot-eval.path disabled. See the [live learner guide](../engine/live/README.md) to resume a private checkpoint. The old movement state is historical. It excludes private keys, passwords, live profiles, chats, match databases, logs, replays and private player records. The public site is included. Unrelated VPS services, download APKs, data chunks and site verification files are outside this snapshot.

For continuity, maintain a separate encrypted, consistent backup of /var/lib/opa-3v3/lobby.sqlite3 (use SQLite backup), /var/lib/rbarchive/verified.json, public/*.json.gz, any eligible unsynced .zip and .r4 files, and newer learning state. Restore these together under the corresponding paths after mounting and before starting services. Preserve ownership, file permissions and match IDs. The publisher rebuilds public indexes and listed markers. The Storage Box alone cannot recover the database, timestamps and result associations. If history is lost, start with a separate empty archive namespace to avoid reusing match IDs against an old ledger.

Use a dedicated SSH key at /root/.ssh/rbot_storage mode 0600. Authorise its public half on the replay-only subaccount. Check the HOST in auto/rbbox.py and independently confirm the SSH host key in auto/box.host for port 23. Verify access before enabling rbbox.timer and rbfetch.socket with systemctl enable --now. The uploader checks SHA-256, uses archive/ under that account and runs every 15 minutes subject to idle checks. Verify journalctl -u rbbox -u rb4 -u rbarchive and an archived download. Do not import games under ten minutes.

## Rebuilding the live player from source

Keep the packaged executables as the fallback. In a separate build directory with REPO set to the absolute path to this repository, use the build dependencies listed in recovery/Dockerfile.

    git clone https://github.com/Warzone2100/warzone2100.git src
    git -C src checkout "$(cat "$REPO/engine/revision")"
    git -C src submodule update --init --recursive
    git -C src apply "$REPO/engine/live/player.patch"
    cp "$REPO"/engine/current/mobile-room*.inc src/src/
    python3 "$REPO/engine/live/embed.py" src/src/rbot-controller.inc
    bash "$REPO/engine/configure.sh"

The live player embeds T6 checkpoint 016 with a numeric bridge. Verify any rebuilt executable independently, then update ENGINE_HASH in auto/live5.py and the recovery manifest when packaging it. The V6 capture sources and camera builder are in lab/current/RBot-Replay4D/backlog91/v6. The packaged capture6 is the recovery binary. Historical player and evaluation patches are documented in BASELINE.md. Revalidate any rebuilt binaries independently before deployment.

## Additional clients

The standard restore includes both clients and their libraries. The offline smoke test checks both host slots and lobby joining using mock processes. It checks the embedded GateHold source and launches binaries with --version only. It does not simulate construction or combat.

For each build start in a fresh directory with the pinned checkout and submodules from the first three source commands above. Apply only the specified patch.

**GateHold** uses the fixed controller from the restored tree.

    git -C src apply "$REPO/engine/current/gatehold.patch"
    cp "$REPO"/engine/current/mobile-room*.inc src/src/
    cp /tmp/rbot-stage/gatehold-controller.inc src/src/rbot-controller.inc
    bash "$REPO/engine/configure.sh"
    strip -o engine b/src/warzone2100

Keep the original controller bytes in opt/opa-3v3/gatehold-810e8d3a. The include uses LF. This client remains offline for comparison. Verify and update the binary hash if intentionally replacing the packaged executable after a rebuild.

**RB Useful FFA** uses a dedicated host for rb.json.

    git -C src apply "$REPO/engine/current/rb-vtol.patch"
    bash "$REPO/engine/configure.sh"
    strip -o rbot-player b/src/warzone2100

The packaged host lives under opt/opa-3v3/rb-off with its own lib directory.
