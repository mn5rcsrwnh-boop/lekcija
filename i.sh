#!/bin/bash
# Jednokratna postavka iz Oracle Cloud Shella.
cd "$(mktemp -d)" || exit 1
H=ubuntu@130.61.233.58; S="-i $HOME/.ssh/lekcija -o StrictHostKeyChecking=accept-new"
curl -fsSL https://codeload.github.com/mn5rcsrwnh-boop/lekcija/tar.gz/refs/heads/main | tar xz --strip-components=1 || { echo "STOP: GitHub nije dostupan"; exit 1; }
N=lekcija-backup; P=
oci os bucket get -bn $N >/dev/null 2>&1 || oci os bucket create -c "$OCI_TENANCY" --name $N >/dev/null
P=$(oci os preauth-request create -bn $N --name server-upload --access-type AnyObjectWrite --time-expires 2030-12-31T00:00:00Z --query 'data."access-uri"' --raw-output)
[ -n "$P" ] && (umask 077; echo "https://objectstorage.$OCI_REGION.oraclecloud.com$P" > server/.backup-url)
tar cz server | ssh $S $H 'set -e; W=$(mktemp -d); tar xz -C $W; cd $W/server
sudo install -m 700 pull.sh backup.sh /opt/lekcija/
[ -f .backup-url ] && sudo install -m 600 .backup-url /opt/lekcija/.backup-url
echo "*/3 * * * * root /opt/lekcija/pull.sh >> /var/log/lekcija-pull.log 2>&1" | sudo tee /etc/cron.d/lekcija-pull >/dev/null
echo "30 3 * * * root /opt/lekcija/backup.sh >> /var/log/lekcija-backup-oci.log 2>&1" | sudo tee /etc/cron.d/lekcija-backup-oci >/dev/null
cd /; rm -rf $W
sudo /opt/lekcija/pull.sh; sudo cat /opt/lekcija/app/stanje.txt; echo "AUTOMATIKA OK"
sudo /opt/lekcija/backup.sh || echo "KOPIJA NIJE USPJELA"
echo KRAJ'
rm -f server/.backup-url
