import unittest
from unittest.mock import patch
import rootless_gate as g


def good():
    return dict(unprivileged=True, architecture='aarch64', kernel='5.15.0', selinux='Enforcing',
                tools=dict.fromkeys(g.TOOLS,True), packages=dict.fromkeys(g.PACKAGES,True),
                user_namespaces=100, net_ns=True, mount_pid_ipc_ns=True,
                home_free=25*g.GIB, root_free=25*g.GIB, ram_available=16*g.GIB, cpus=8,
                nproc_soft=4096,nproc_hard=4096,swap_active=False,memory_psi=True,
                own_cgroup_v2=True,user_controllers=sorted(g.CONTROLLERS),user_subtree=sorted(g.CONTROLLERS),
                subtree_writable_hint=True,manager_state='running',linger='yes')


class GateTests(unittest.TestCase):
    def test_positive_never_authorizes(self):
        r=g.assess(good())
        self.assertEqual(r['status'],'QUALIFICATION_HINT_ONLY')
        for k in ('dispatch_authorized','installation_performed','hard_limits_verified','sandbox_verified'):
            self.assertFalse(r[k])
    def test_negative_cases(self):
        for k,v,code in [('unprivileged',False,'HOST_IDENTITY'),('architecture','x86_64','HOST_IDENTITY'),
                         ('kernel',None,'KERNEL_SELINUX_UNKNOWN'),('selinux',None,'KERNEL_SELINUX_UNKNOWN'),
                         ('tools',{},'TOOL_MISSING'),('packages',{},'PKG_MISSING'),
                         ('user_namespaces',0,'NS_USER_NET'),('net_ns',False,'NS_USER_NET'),
                         ('mount_pid_ipc_ns',False,'NS_MOUNT_PID_IPC'),('home_free',None,'DISK_RESERVE'),
                         ('root_free',14*g.GIB,'DISK_RESERVE'),('ram_available',7*g.GIB,'RAM_CPU_RESERVE'),
                         ('cpus',1,'RAM_CPU_RESERVE'),('nproc_soft',128,'NPROC_UNPROVEN'),
                         ('swap_active',None,'MEMORY_PRESSURE_UNPROVEN'),('swap_active',True,'MEMORY_PRESSURE_UNPROVEN'),
                         ('memory_psi',False,'MEMORY_PRESSURE_UNPROVEN'),('user_subtree',[],'CGROUP_DELEGATION_UNPROVEN'),
                         ('subtree_writable_hint',False,'CGROUP_DELEGATION_UNPROVEN'),('linger','no','MANAGER_LIFETIME_UNPROVEN'),
                         ('manager_state',None,'MANAGER_LIFETIME_UNPROVEN')]:
            with self.subTest(k=k,v=v):
                d=good();d[k]=v;r=g.assess(d)
                self.assertEqual(r['status'],'BLOCKED');self.assertIn(code,r['reasons']);self.assertFalse(r['dispatch_authorized'])
    def test_tokens(self):
        self.assertIsNone(g.token('secret\nvalue'));self.assertIsNone(g.number('-1'));self.assertEqual(g.number('42'),42)
    def test_command_no_stdin(self):
        with patch.object(g.shutil,'which',return_value='/usr/bin/true'), patch.object(g.subprocess,'run') as run:
            run.return_value.returncode=0;run.return_value.stdout=b''
            self.assertEqual(g.command('true'),'');self.assertEqual(run.call_args.kwargs['stdin'],g.subprocess.DEVNULL)
            self.assertEqual(run.call_args.kwargs['timeout'],4)
    def test_no_namespace_as_root(self):
        with patch.object(g.os,'getuid',return_value=0), patch.object(g,'command',return_value=None) as cmd:
            r=g.observe();self.assertFalse(r['net_ns']);self.assertFalse(r['mount_pid_ipc_ns'])
            self.assertFalse(any(c.args[0]=='unshare' for c in cmd.call_args_list))

if __name__=='__main__':
    unittest.main()
