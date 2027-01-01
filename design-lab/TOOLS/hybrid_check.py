"""Read-only structural check of a declared hybrid design plan; no network or authority."""
import argparse
import datetime
import json
import re
import sys
from urllib.parse import urlsplit
import project_io as io

FORMAT = 'DL-HYBRID-PLAN-1'
ID = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}\Z')
LIMITS = 'Controllo dichiarativo: fonti, diritti, consenso, sicurezza, esecuzione e divertimento non verificati.'


def need(ok, msg):
    if not ok:
        raise io.Invalid(msg)


def shape(value, keys):
    need(type(value) is dict and set(value) == set(keys), 'Campi non validi')


def word(value):
    need(type(value) is str and 0 < len(value) <= 1000 and bool(value.strip()), 'Testo non valido')
    need(not any(ord(c) < 32 or ord(c) == 127 for c in value), 'Controlli nel testo')
    return value


def ident(value):
    need(type(value) is str and ID.fullmatch(value) is not None, 'ID non valido')
    return value


def choice(value, options):
    need(type(value) is str and value in options, 'Valore non ammesso')
    return value


def seq(value, limit):
    need(type(value) is list and len(value) <= limit, 'Lista non valida o troppo lunga')
    return value


def unique_rows(rows, keys, limit):
    result = {}
    for row in seq(rows, limit):
        shape(row, keys)
        key = ident(row['id'])
        need(key not in result, 'ID duplicato')
        result[key] = row
    return result


def checked_url(value):
    word(value)
    try:
        parsed = urlsplit(value)
        need(parsed.scheme in ('http', 'https') and bool(parsed.hostname) and
             parsed.username is None and parsed.password is None and
             not any(c.isspace() for c in value), 'URL non valido')
        _ = parsed.port
    except ValueError as exc:
        raise io.Invalid('URL non valido') from exc


def date(value):
    word(value)
    try:
        need(datetime.date.fromisoformat(value).isoformat() == value, 'Data non valida')
    except ValueError as exc:
        raise io.Invalid('Data non valida') from exc


def review(plan):
    io.canonical(plan)
    shape(plan, ('format', 'mode', 'reference_status', 'sources', 'phases', 'resources', 'bridges', 'terminal', 'hidden_information'))
    need(plan['format'] == FORMAT, 'Formato non supportato')
    choice(plan['mode'], ('A', 'B', 'C', 'D'))
    reference = choice(plan['reference_status'], ('ORIGINAL_ONLY', 'RESOLVED', 'UNRESOLVED'))
    issues = []

    def flag(code, field):
        issues.append({'code': code, 'field': field})

    sources = unique_rows(plan['sources'], ('id', 'game', 'edition', 'publisher', 'url', 'consulted_on', 'mechanic', 'verification', 'terms', 'reuse'), 32)
    if reference == 'UNRESOLVED' or reference == 'RESOLVED' and not sources or reference == 'ORIGINAL_ONLY' and sources:
        flag('REFERENCE_REVIEW', 'reference_status')
    for key, source in sources.items():
        for field in ('game', 'edition', 'publisher', 'mechanic', 'terms'):
            word(source[field])
        checked_url(source['url'])
        date(source['consulted_on'])
        verification = choice(source['verification'], ('VERIFIED', 'UNCERTAIN', 'CONFLICTING'))
        reuse = choice(source['reuse'], ('ABSTRACT_ORIGINAL', 'LICENSED', 'UNCERTAIN', 'PROHIBITED'))
        if verification != 'VERIFIED' or reuse in ('UNCERTAIN', 'PROHIBITED'):
            flag('SOURCE_REVIEW', 'sources.' + key)

    resources = unique_rows(plan['resources'], ('id', 'authority'), 64)
    for item in resources.values():
        ident(item['authority'])
    phases = unique_rows(plan['phases'], ('id', 'authority', 'time_model', 'writes'), 16)
    need(bool(phases), 'Serve almeno una fase')
    for key, phase in phases.items():
        authority = ident(phase['authority'])
        if choice(phase['time_model'], ('SEQUENTIAL', 'SIMULTANEOUS')) == 'SIMULTANEOUS':
            flag('TIME_REVIEW', 'phases.' + key)
        writes = [ident(x) for x in seq(phase['writes'], 64)]
        need(len(writes) == len(set(writes)), 'Scrittura duplicata')
        for resource in writes:
            if resource not in resources or resources[resource]['authority'] != authority:
                flag('AUTHORITY_CONFLICT', 'phases.' + key + '.' + resource)
    bridges = unique_rows(plan['bridges'], ('id', 'from_phase', 'to_phase', 'resource', 'authority', 'effect_key'), 32)
    effect_keys = set()
    for key, bridge in bridges.items():
        source, target, resource, authority, effect = (ident(bridge[k]) for k in ('from_phase', 'to_phase', 'resource', 'authority', 'effect_key'))
        if source == target or source not in phases or target not in phases:
            flag('BRIDGE_PHASE', 'bridges.' + key)
        if resource not in resources or resources[resource]['authority'] != authority or target not in phases or phases[target]['authority'] != authority or resource not in phases[target]['writes']:
            flag('BRIDGE_AUTHORITY', 'bridges.' + key)
        if effect in effect_keys:
            flag('DUPLICATE_EFFECT', 'bridges.' + key)
        effect_keys.add(effect)
    terminal = plan['terminal']
    shape(terminal, ('success', 'failure', 'priority', 'max_turns'))
    word(terminal['success']); word(terminal['failure'])
    choice(terminal['priority'], ('SUCCESS_FIRST', 'FAILURE_FIRST', 'MUTUALLY_EXCLUSIVE'))
    need(type(terminal['max_turns']) is int and 1 <= terminal['max_turns'] <= 256, 'Limite turni non valido')
    if terminal['success'] == terminal['failure']:
        flag('TERMINAL_CONFLICT', 'terminal')
    hidden = plan['hidden_information']
    shape(hidden, ('present', 'handling'))
    need(type(hidden['present']) is bool, 'Flag segreti non valido')
    handling = choice(hidden['handling'], ('NONE', 'HUMAN', 'VERIFIED_VIEW', 'SHARED_CHAT', 'UNVERIFIED'))
    if hidden['present'] and handling not in ('HUMAN', 'VERIFIED_VIEW') or not hidden['present'] and handling != 'NONE':
        flag('HIDDEN_REVIEW', 'hidden_information')
    return {'status': 'REVIEW_REQUIRED' if issues else 'STRUCTURE_OK', 'issues': issues, 'limits': LIMITS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['review'])
    parser.add_argument('plan')
    args = parser.parse_args()
    try:
        result = review(io.parse_file(args.plan, limit=128 * 1024))
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result['status'] == 'STRUCTURE_OK' else 2
    except (io.Invalid, OSError, ValueError, TypeError) as exc:
        print('Piano non valido:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
