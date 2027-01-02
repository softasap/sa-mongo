import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_mongod_binary(host):
    mongod = host.run('mongod --version')
    assert mongod.rc == 0
    assert 'db version v' in mongod.stdout


def test_mongosh_binary(host):
    mongosh = host.run('mongosh --version')
    assert mongosh.rc == 0
    assert mongosh.stdout.strip()[0].isdigit()
