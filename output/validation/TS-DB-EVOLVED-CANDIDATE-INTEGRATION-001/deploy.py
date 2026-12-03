from install import install
from rollback import DEFAULT_ROOT, restore
from verify_installed import verify

try:
    install(DEFAULT_ROOT)
    verify()
except Exception:
    print('Mandatory install/check failed; restoring previous files.')
    print(restore(DEFAULT_ROOT, apply=True))
    raise
