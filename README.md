sa-mongo
========

[![Build Status](https://github.com/softasap/sa-mongo/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-mongo/actions?query=workflow%3ACI)

Role to install MongoDB from the official `mongodb-org` packages
(repo.mongodb.org / repo.mongodb.com). Every major series that MongoDB still
ships with server packages for at least one supported platform is wired and
selectable; the default tracks the current upstream recommended release.


Supported MongoDB series
------------------------

Series selector:

```
mongo_version: "9.0"  # "6.0" | "7.0" | "8.0" | "9.0"
mongo_family: "org"   # "org" | "enterprise"
```

| Distribution | MongoDB 6.0 | MongoDB 7.0 | MongoDB 8.0 | MongoDB 9.0 |
| ------------ |:-----------:|:-----------:|:-----------:|:-----------:|
| Ubuntu 22.04 (jammy) | :white_check_mark: | :white_check_mark: | :white_check_mark: | :white_check_mark: |
| Ubuntu 24.04 (noble) | :no_entry: | :no_entry: | :white_check_mark: | :white_check_mark: |
| Debian 12 (bookworm) | :no_entry: | :white_check_mark: | :white_check_mark: | :white_check_mark: |
| Debian 13 (trixie) | :no_entry: | :no_entry: | :no_entry: | :white_check_mark: |
| EL9 (Rocky/Alma/RHEL 9) | :white_check_mark: | :white_check_mark: | :white_check_mark: | :white_check_mark: |

- :white_check_mark: - installable from the official repo for that series
- :no_entry: - that repo tree carries no server packages for the series
  (suite may exist with only shell/tools)

Check for mongodb EOL for versions. Generally, you should target latest or
previous release. Historic releases are provided for compatibility with old
deployments that were using that role.

Dropped series (evidence-verified 2026-12-29 against repo.mongodb.org):

- **MongoDB 4.4 and 5.0** — MongoDB purged `mongodb-org-server` from every
  current apt suite and yum repo tree (only `mongodb-mongosh`, atlas and
  tools packages remain there). There is no supported OS this role targets
  where 4.4/5.0 can still be installed from official packages.
- Legacy choices `2.6`, `3`, `3.2`, `3.4`, `3.6`, `4.0`, `4.2` — those repos
  are EOL upstream and the old per-version wiring (apt-key, upstart init,
  monit, legacy `mongo` shell) is gone. Pin the previous role major
  (pre-migration) if you must provision such ancient series.

**Alpine is not supported**: MongoDB publishes no official Alpine/musl
packages (the apk `mongodb` server package was dropped from the Alpine
community repo; only stale `mongodb-tools` remains).

Version is controlled by `mongo_version` parameter (verified live against
endoflife.date + repo.mongodb.org on 2026-12-29; 9.0 is the current
recommended major, latest 9.0.9).


Example:

Simple

```YAML


     - {
         role: "sa_mongo",
         mongo_version: "9.0"
       }

```

Advanced:

```YAML


     - {
         role: "sa_mongo",
         mongo_version: "9.0",
         mongo_family: "enterprise"
       }

```

What the role does
------------------

- wires the official apt repo (deb822 signed-by keyring under
  `/usr/share/keyrings/mongodb-server-<series>.gpg`) or the yum repo
  (`/etc/yum.repos.d/mongodb-org-<series>.repo`) for the chosen series
- installs the `mongodb-org` metapackage (server, mongosh, tools)
- ensures the data directory `/var/lib/mongodb` (override with
  `mongo_data_path`)
- patches `/etc/mongod.conf` (bindIp via `mongo_bind_ip`, extend
  `mongo_conf_properties` for more)
- starts and enables the `mongod` service
- optionally holds the mongodb packages at the installed version
  (`option_pin_version`, Debian family — dpkg holds; the legacy
  `dpkg --set-selections` shell approach replaced by `dpkg_selections`)
- optionally installs the `yq` companion tool (`option_install_yq`,
  pinned `yq_version` with sha256)

Activate authorization from the console
---------------------------------------

```shell
mongosh --eval "use admin; db.createUser({user: \"master\", pwd: \"ofthe7keys\",roles: [ { role:\"userAdminAnyDatabase\", db: \"admin\" } ]})"
sudo yq e ".security.authorization = \"enabled\"" -i /etc/mongod.conf
sudo service mongod restart
mongosh --port 27017  --authenticationDatabase "admin" -u "master" -p
```

(legacy examples used the `mongo` shell — removed upstream since MongoDB
6.0; `mongosh` is the replacement, installed by `mongodb-org`.)

Usage with ansible galaxy workflow
----------------------------------

If you installed the sa_mongo role using the command


`
   ansible-galaxy install softasap.sa_mongo
`

the role will be available in the folder library\softasap.mongo.
Please adjust the path accordingly.

```YAML

     - {
         role: "softasap.sa_mongo"
       }

```

Development / testing
---------------------

Molecule scenarios (see `molecule/`):

- `default` (libvirt VMs): platform x major matrix exercising every wired
  series — ubuntu2404@9.0, ubuntu2404@8.0, ubuntu2204@7.0, ubuntu2204@6.0,
  debian13@9.0, rocky9@6.0, rocky9@9.0 — with per-host
  `mongo_expected_series` asserts and a mongosh write/read GOLD round-trip.
- `docker` (ubuntu2404 + ubuntu2604 containers, systemd via the safe
  cgroup-v2 recipe): default 9.0 series, same GOLD check.

```shell
poetry install
MOLECULE_TEST_ROLE=sa-mongo poetry run molecule test -s default
MOLECULE_TEST_ROLE=sa-mongo poetry run molecule test -s docker
```

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Reach us:

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)

Discover other roles at  http://www.softasap.com/roles/registry_generated.html

visit our blog at http://www.softasap.com/blog/archive.html
