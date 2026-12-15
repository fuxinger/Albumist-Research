import {oracleProgress} from './oracle-progress.mjs';
const now=1767225900000;
const cases=[
  [
    null,
    "UNKNOWN"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      }
    },
    "LAUNCH_CONFIRMED_TERMINAL_PENDING"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "bad",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      }
    },
    "PIN_MISMATCH"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "STARTED",
        "exit_code": 0
      }
    },
    "LAUNCH_STARTED"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:04:55Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 100
      }
    },
    "PROGRESS_REPORTED"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:02:55Z",
        "stage_started_utc": "2026-01-01T00:02:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 100
      }
    },
    "STALE_HEARTBEAT"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:06:00Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 100
      }
    },
    "INVALID_HEARTBEAT"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:04:55Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 305
      }
    },
    "INVALID_HEARTBEAT"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:04:55Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60
        },
        "observed_cases": 100
      }
    },
    "INVALID_HEARTBEAT"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "bad",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:04:55Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 100
      }
    },
    "HEARTBEAT_PIN_MISMATCH"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "result": {
        "schema": "albumist-a133-k0-projection-v1",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "campaign": "K0",
        "expected_cases": 304,
        "status": "K0_PASSED_REPORTED",
        "passed": true,
        "observed_cases": 304,
        "seconds": 81
      },
      "heartbeat": {
        "schema": "albumist-oracle-heartbeat-v1",
        "task": "a133-lean-install-v2",
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "utc": "2026-01-01T00:04:55Z",
        "stage_started_utc": "2026-01-01T00:04:00Z",
        "stage": "k0",
        "sequence": 6,
        "completed": {
          "toolchain": 60,
          "packages": 60,
          "smoke": 10,
          "checkout": 10,
          "build": 100
        },
        "observed_cases": 100
      }
    },
    "K0_PASSED_REPORTED"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "result": {
        "schema": "albumist-a133-k0-projection-v1",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "campaign": "K0",
        "expected_cases": 304,
        "status": "K0_PASSED_REPORTED",
        "passed": false,
        "observed_cases": 304,
        "seconds": 81
      }
    },
    "UNVERIFIED_TERMINAL"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "result": {
        "schema": "albumist-a133-k0-projection-v1",
        "app_commit": "98e4a1d746bef8b2b8e71fe4a56e12f55cfda111",
        "campaign": "K0",
        "expected_cases": 304,
        "status": "BLOCKED",
        "passed": false,
        "observed_cases": 304,
        "seconds": 81
      }
    },
    "BLOCKED"
  ],
  [
    {
      "schema": "albumist-oracle-progress-input-v1",
      "receipt": {
        "commit": "eef727c3d2316aa0b39c72281d24392c7d548bf1",
        "blob": "a0691bceaaa7b67c32daede9cac556c0aa78f54e",
        "utc": "2026-01-01T00:00:00Z",
        "status": "SUCCEEDED",
        "exit_code": 0
      },
      "result": {
        "schema": "albumist-a133-k0-projection-v1",
        "app_commit": "bad",
        "campaign": "K0",
        "expected_cases": 304,
        "status": "K0_PASSED_REPORTED",
        "passed": true,
        "observed_cases": 304,
        "seconds": 81
      }
    },
    "INVALID_TERMINAL"
  ]
];
for(const [input,want] of cases)if(oracleProgress(input,now).state!==want)throw Error(want);
const b={"schema":"albumist-oracle-progress-input-v1","receipt":{"commit":"eef727c3d2316aa0b39c72281d24392c7d548bf1","blob":"a0691bceaaa7b67c32daede9cac556c0aa78f54e","utc":"2026-01-01T00:00:00Z","status":"SUCCEEDED","exit_code":0}};
const beat={"schema":"albumist-oracle-heartbeat-v1","task":"a133-lean-install-v2","commit":"eef727c3d2316aa0b39c72281d24392c7d548bf1","blob":"a0691bceaaa7b67c32daede9cac556c0aa78f54e","app_commit":"98e4a1d746bef8b2b8e71fe4a56e12f55cfda111","utc":"2026-01-01T00:04:55Z","stage_started_utc":"2026-01-01T00:04:00Z","stage":"k0","sequence":6,"completed":{"toolchain":60,"packages":60,"smoke":10,"checkout":10,"build":100},"observed_cases":100};
const terminal={"schema":"albumist-a133-k0-projection-v1","app_commit":"98e4a1d746bef8b2b8e71fe4a56e12f55cfda111","campaign":"K0","expected_cases":304,"status":"K0_PASSED_REPORTED","passed":true,"observed_cases":304,"seconds":81};
if(oracleProgress(b,now).count!==null||oracleProgress({...b,heartbeat:beat},now).count!==100||oracleProgress({...b,result:terminal},now).count!==304||oracleProgress(b,now+3000000).state!=='TERMINAL_OVERDUE')throw Error('count/deadline');
console.log('18/18 checks passed');
