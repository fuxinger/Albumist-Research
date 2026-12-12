"""Offline shadow decisions and non-overwriting SQLite snapshots.

No network, provider calls, launch, credentials, or real authorization. Caller
must establish origin of the pinned evidence and exclusive recovery ownership.
"""
import hashlib
import os
import sqlite3
import tempfile
from pathlib import Path
from controller_core import digest, require, HEX


def number(v, lower=0, upper=10**15):
    return type(v) is int and lower <= v <= upper


def shadow_decision(spec, request, evidence, *, evidence_pin, now):
    """Strict integer units, short-lived observations; recommendation only.

    Money in EUR micro-units, capacity in MiB, time in integer UTC seconds.
    Only existing local CPU is considered in this first shadow policy. An
    unknown credit balance, competing writer or missing gate blocks work.
    Cost figures are supplied evidence, not a billing API or guarantee.
    """
    try:
        require(type(spec) is dict and spec.get('scope')=='synthetic-technical-only', 'scope')
        require(type(request) is dict and set(request)=={'spec','provider','cpu','ram_mib','disk_mib','runtime_s','max_cost_microeur'}, 'request fields')
        require(request['spec']==digest(spec) and request['provider']=='existing-oracle-cpu', 'request identity/provider')
        require(type(evidence) is dict and set(evidence)=={'request','observed','expires','deadline','reviewed','existing_host','no_upgrade','exclusive_idle','available_cpu','available_ram_mib','available_disk_mib','reserve_disk_mib','credit_microeur','reserve_credit_microeur','remaining_envelope_microeur','bounded_cost_microeur'}, 'evidence fields')
        require(type(evidence_pin) is str and HEX.fullmatch(evidence_pin) and digest(evidence)==evidence_pin, 'evidence pin')
        require(evidence['request']==digest(request), 'evidence request')
        require(all(evidence[k] is True for k in ('reviewed','existing_host','no_upgrade','exclusive_idle')), 'review/entitlement/ownership')
        require(number(now) and all(number(evidence[k]) for k in ('observed','expires','deadline')), 'time type')
        require(evidence['observed']<=now<evidence['expires']<=evidence['observed']+300, 'stale/future evidence')
        require(all(number(request[k],1) for k in ('cpu','ram_mib','disk_mib','runtime_s')) and request['runtime_s']<=600 and number(request['max_cost_microeur']), 'request bounds')
        require(now+request['runtime_s']<=evidence['deadline'], 'deadline')
        require(all(number(evidence[k]) for k in ('available_cpu','available_ram_mib','available_disk_mib','reserve_disk_mib','credit_microeur','reserve_credit_microeur','remaining_envelope_microeur','bounded_cost_microeur')), 'unknown capacity/cost')
        require(request['cpu']<=evidence['available_cpu'] and request['ram_mib']<=evidence['available_ram_mib'], 'capacity')
        require(request['disk_mib']+evidence['reserve_disk_mib']<=evidence['available_disk_mib'], 'disk reserve')
        cost=evidence['bounded_cost_microeur']
        require(cost<=request['max_cost_microeur'] and cost<=evidence['remaining_envelope_microeur'] and cost+evidence['reserve_credit_microeur']<=evidence['credit_microeur'], 'credit/envelope')
    except (ValueError,TypeError,KeyError,OverflowError,RecursionError) as exc:
        return {'state':'BLOCKED','reason':str(exc),'dispatch_authorized':False}
    return {'state':'SHADOW_ELIGIBLE','reason':'fixture contract satisfied','dispatch_authorized':False}


def file_digest(path):
    h = hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def snapshot(ledger, destination):
    """Publish a fresh consistent backup without replacing existing files.

    Destination directory must already be authorized and trusted. Snapshot is
    not permission to restore or activate a second writer. SQLite backup
    captures committed data, not external worker state or external artifacts.
    """
    dest=Path(destination)
    require(not ledger.db.in_transaction, 'active transaction')
    require(not os.path.lexists(dest), 'destination exists')
    fd,name=tempfile.mkstemp(prefix='.albumist-snapshot-',dir=dest.parent)
    os.close(fd)
    try:
        target=sqlite3.connect(name)
        try:
            ledger.db.backup(target)
            require(target.execute('PRAGMA integrity_check').fetchall()==[('ok',)], 'integrity check')
            require(not target.execute('PRAGMA foreign_key_check').fetchall(), 'foreign key check')
        finally:
            target.close()
        with open(name,'rb') as f: os.fsync(f.fileno())
        manifest={'schema':'offline-snapshot-v1','sha256':file_digest(name),'bytes':os.stat(name).st_size}
        os.link(name,dest)  # same-filesystem, no-clobber publication
        dirfd=os.open(dest.parent,os.O_RDONLY|os.O_DIRECTORY)
        try: os.fsync(dirfd)
        finally: os.close(dirfd)
        return manifest
    finally:
        os.unlink(name)


def inspect_snapshot(path, manifest):
    """Read-only inspection, never activates a restored ledger."""
    p=Path(path)
    require(type(manifest) is dict and set(manifest)=={'schema','sha256','bytes'} and manifest['schema']=='offline-snapshot-v1', 'manifest')
    require(not p.is_symlink() and p.is_file() and p.stat().st_size==manifest['bytes'] and file_digest(p)==manifest['sha256'], 'snapshot identity')
    db=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not db.execute('PRAGMA foreign_key_check').fetchall(), 'snapshot integrity')
        states=dict(db.execute('SELECT id,state FROM tasks ORDER BY id'))
    finally: db.close()
    require(file_digest(p)==manifest['sha256'], 'snapshot changed')
    return {'states':states,'activation_authorized':False}
