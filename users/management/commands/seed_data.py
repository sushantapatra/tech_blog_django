from django.core.management.base import BaseCommand
from users.models import Role, Module, Action, RolePermission

class Command(BaseCommand):
    help = 'Seed initial data: roles, modules, actions, and role permissions'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')

        # ---------- Actions ----------
        actions_data = [
            {'name': 'View', 'code': 'view'},
            {'name': 'Add', 'code': 'add'},
            {'name': 'Update', 'code': 'update'},
            {'name': 'Delete', 'code': 'delete'},
            {'name': 'Export', 'code': 'export'},
            {'name': 'Import', 'code': 'import'},
        ]
        actions = {}
        for act in actions_data:
            obj, created = Action.objects.get_or_create(code=act['code'], defaults={'name': act['name']})
            actions[act['code']] = obj
            if created:
                self.stdout.write(f'  Created action: {obj.name}')
            else:
                self.stdout.write(f'  Action already exists: {obj.name}')

        # ---------- Modules ----------
        modules_data = [
            {'name': 'Posts', 'code': 'posts', 'icon': 'file-text', 'order': 1},
            {'name': 'Categories', 'code': 'categories', 'icon': 'folder', 'order': 2},
            {'name': 'Tags', 'code': 'tags', 'icon': 'tags', 'order': 3},
            {'name': 'Comments', 'code': 'comments', 'icon': 'comments', 'order': 4},
            {'name': 'Media Library', 'code': 'media', 'icon': 'image', 'order': 5},
            {'name': 'Users', 'code': 'users', 'icon': 'users', 'order': 6},
            {'name': 'Roles & Permissions', 'code': 'roles', 'icon': 'shield', 'order': 7},
            {'name': 'Site Settings', 'code': 'site_settings', 'icon': 'cog', 'order': 8},
            {'name': 'Audit Logs', 'code': 'audit_logs', 'icon': 'history', 'order': 9},
        ]
        modules = {}
        for mod in modules_data:
            obj, created = Module.objects.get_or_create(
                code=mod['code'],
                defaults={
                    'name': mod['name'],
                    'icon': mod.get('icon'),
                    'order': mod.get('order', 0)
                }
            )
            modules[mod['code']] = obj
            if created:
                self.stdout.write(f'  Created module: {obj.name}')
            else:
                self.stdout.write(f'  Module already exists: {obj.name}')

        # ---------- Roles ----------
        roles_data = [
            {'name': 'Super Admin', 'code': 'super_admin'},
            {'name': 'Admin', 'code': 'admin'},
            {'name': 'Author', 'code': 'author'},
            {'name': 'Reader', 'code': 'reader'},
        ]
        roles = {}
        for role in roles_data:
            obj, created = Role.objects.get_or_create(code=role['code'], defaults={'name': role['name']})
            roles[role['code']] = obj
            if created:
                self.stdout.write(f'  Created role: {obj.name}')
            else:
                self.stdout.write(f'  Role already exists: {obj.name}')

        # ---------- Role Permissions ----------
        # Define mapping: role_code -> module_code -> list of action codes
        permissions_map = {
            'super_admin': {
                # all modules, all actions
                'posts': ['view', 'add', 'update', 'delete'],
                'categories': ['view', 'add', 'update', 'delete'],
                'tags': ['view', 'add', 'update', 'delete'],
                'comments': ['view', 'add', 'update', 'delete'],
                'media': ['view', 'add', 'update', 'delete'],
                'users': ['view', 'add', 'update', 'delete'],
                'roles': ['view', 'add', 'update', 'delete'],
                'site_settings': ['view', 'add', 'update', 'delete'],
                'audit_logs': ['view', 'add', 'update', 'delete'],
            },
            'admin': {
                'posts': ['view', 'add', 'update', 'delete'],
                'categories': ['view', 'add', 'update', 'delete'],
                'tags': ['view', 'add', 'update', 'delete'],
                'comments': ['view', 'add', 'update', 'delete'],
                'media': ['view', 'add', 'update', 'delete'],
                'users': ['view', 'add', 'update', 'delete'],
                'roles': ['view'],  # only view
                'site_settings': ['view', 'add', 'update', 'delete'],
                'audit_logs': ['view', 'add', 'update', 'delete'],
            },
            'author': {
                'posts': ['view', 'add', 'update'],
                'categories': ['view'],
                'tags': ['view', 'add'],
                'comments': ['view', 'add', 'update', 'delete'],
                'media': ['view', 'add'],
            },
            'reader': {},  # no module access
        }

        for role_code, module_perms in permissions_map.items():
            role = roles[role_code]
            for module_code, action_codes in module_perms.items():
                module = modules[module_code]
                for action_code in action_codes:
                    action = actions[action_code]
                    obj, created = RolePermission.objects.get_or_create(
                        role=role,
                        module=module,
                        action=action
                    )
                    if created:
                        self.stdout.write(f'  Perm: {role.name} | {module.name} | {action.name}')
                    # else skip

        self.stdout.write(self.style.SUCCESS('Seed data completed successfully!'))