"""A133-GIT-CI/r1 transport-only probe; no app, storage, network or subprocess."""
import os
import sys

if __name__ == "__main__":
    if len(sys.argv) != 1 or os.getuid() == 0 or os.uname().machine != "aarch64":
        sys.exit(75)
    print("A133_GIT_CI_TRANSPORT_OK", flush=True)
