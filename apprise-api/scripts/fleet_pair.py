"""Feed paired Caddy admission from two protected sender credential reads."""
import os
import re
import secrets
import stat


def handoff(account, read_source, read_sender, first, second):
    """Invoke from the existing coordinator only after both admissions."""
    import bcrypt
    if account not in ('kuma-alerts', 'windows-reposync', 'ntp-release-51', 'ntp-release-50'):
        raise ValueError('unexpected account')
    left, right = os.fstat(first), os.fstat(second)
    if not (stat.S_ISFIFO(left.st_mode) and stat.S_ISFIFO(right.st_mode)) or os.path.samestat(left, right):
        raise PermissionError('expected separate pipes')
    password = read_source()
    pattern = rb'[!-~]{48}' if account.startswith('ntp-release-') else rb'[!-~]{24,72}'
    if not re.fullmatch(pattern, password) or not secrets.compare_digest(password, read_sender()):
        raise PermissionError('sender custody mismatch')
    verifier = bcrypt.hashpw(password, bcrypt.gensalt(rounds=12))
    if not bcrypt.checkpw(password, verifier):
        raise PermissionError('verification failed')
    line = account.encode('ascii') + b' ' + verifier + b'\n'
    if os.write(first, line) != len(line) or os.write(second, line) != len(line):
        raise RuntimeError('incomplete credential handoff')
