{
    'name': 'نظام إدارة الموارد البشرية / HR Management System',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'نظام شامل لإدارة الموارد البشرية السعودي / Comprehensive Saudi HR Management System',
    'description': """
        نظام إدارة الموارد البشرية / HR Management System
        ==================================================
        * إدارة بيانات الموظفين / Employee Profile Management
        * نظام الحضور والانصراف المرن / Flexible Attendance & Shift Management
        * حاسبة مكافأة نهاية الخدمة / End of Service Calculator (Saudi Labor Law)
        * طباعة السيرة الذاتية / Printable CV Report
        * التوقيع الإلكتروني / Electronic Signature
    """,
    'author': 'Saudi HR System',
    'website': '',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'hr',
        'hr_attendance',
        'hr_contract',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_employee_views.xml',
        'views/hr_attendance_views.xml',
        'views/menus.xml',
        'reports/reports_definition.xml',
        'reports/employee_cv_template.xml',
    ],
    'assets': {},
    'installable': True,
    'application': True,
    'auto_install': False,
}
