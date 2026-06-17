# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class HrShiftConfig(models.Model):
    _name = 'hr.shift.config'
    _description = 'إعدادات الورديات / Shift Configuration'
    _order = 'name'

    name = fields.Char(
        string="اسم الوردية / Shift Name",
        required=True,
    )
    active = fields.Boolean(
        string="نشط / Active",
        default=True,
    )
    shift_type = fields.Selection(
        selection=[
            ('single', 'وردية واحدة / Single Shift'),
            ('double', 'ورديتان / Two Shifts'),
        ],
        string="نوع الوردية / Shift Type",
        required=True,
        default='single',
    )

    # ── الوردية الأولى / First Shift ──
    shift1_start = fields.Float(
        string="بداية الوردية الأولى / 1st Shift Start",
        required=True,
        default=9.0,
        help="الوقت بصيغة 24 ساعة (مثال: 9.0 = 9:00 صباحاً) / Time in 24h format (e.g., 9.0 = 9:00 AM)",
    )
    shift1_end = fields.Float(
        string="نهاية الوردية الأولى / 1st Shift End",
        required=True,
        default=17.0,
        help="الوقت بصيغة 24 ساعة (مثال: 17.0 = 5:00 مساءً) / Time in 24h format (e.g., 17.0 = 5:00 PM)",
    )

    # ── الوردية الثانية / Second Shift ──
    shift2_start = fields.Float(
        string="بداية الوردية الثانية / 2nd Shift Start",
        default=14.0,
        help="يُستخدم فقط عند اختيار ورديتان / Only used for Two Shifts type",
    )
    shift2_end = fields.Float(
        string="نهاية الوردية الثانية / 2nd Shift End",
        default=23.0,
        help="يُستخدم فقط عند اختيار ورديتان / Only used for Two Shifts type",
    )

    # ── فترة السماح / Grace Period ──
    grace_period_minutes = fields.Integer(
        string="فترة السماح (دقائق) / Grace Period (Minutes)",
        default=15,
        help="الحد الأقصى للتأخير المسموح بالدقائق (مثال: 15 = حتى 9:15 صباحاً) / Maximum late arrival tolerance in minutes (e.g., 15 = up to 9:15 AM)",
    )

    # ── عرض الأوقات / Display Times ──
    shift1_start_display = fields.Char(
        string="بداية الوردية 1 / Shift 1 Start Display",
        compute='_compute_display_times',
    )
    shift1_end_display = fields.Char(
        string="نهاية الوردية 1 / Shift 1 End Display",
        compute='_compute_display_times',
    )
    shift2_start_display = fields.Char(
        string="بداية الوردية 2 / Shift 2 Start Display",
        compute='_compute_display_times',
    )
    shift2_end_display = fields.Char(
        string="نهاية الوردية 2 / Shift 2 End Display",
        compute='_compute_display_times',
    )

    @api.depends('shift1_start', 'shift1_end', 'shift2_start', 'shift2_end')
    def _compute_display_times(self):
        for rec in self:
            rec.shift1_start_display = self._float_to_time_str(rec.shift1_start)
            rec.shift1_end_display = self._float_to_time_str(rec.shift1_end)
            rec.shift2_start_display = self._float_to_time_str(rec.shift2_start)
            rec.shift2_end_display = self._float_to_time_str(rec.shift2_end)

    @staticmethod
    def _float_to_time_str(float_time):
        """Convert float time (e.g., 9.25) to readable string (e.g., '09:15 AM')."""
        if not float_time and float_time != 0:
            return ''
        hours = int(float_time)
        minutes = int(round((float_time - hours) * 60))
        period = 'AM' if hours < 12 else 'PM'
        display_hour = hours % 12
        if display_hour == 0:
            display_hour = 12
        return f"{display_hour:02d}:{minutes:02d} {period}"

    @api.constrains('shift1_start', 'shift1_end', 'shift2_start', 'shift2_end', 'shift_type')
    def _check_shift_times(self):
        for rec in self:
            if rec.shift1_start >= rec.shift1_end:
                raise ValidationError(
                    "بداية الوردية الأولى يجب أن تكون قبل نهايتها / "
                    "1st Shift start must be before its end."
                )
            if rec.shift_type == 'double':
                if rec.shift2_start >= rec.shift2_end:
                    raise ValidationError(
                        "بداية الوردية الثانية يجب أن تكون قبل نهايتها / "
                        "2nd Shift start must be before its end."
                    )
                if rec.shift2_start < rec.shift1_end:
                    raise ValidationError(
                        "الوردية الثانية يجب أن تبدأ بعد انتهاء الأولى / "
                        "2nd Shift must start after 1st Shift ends."
                    )


class HrAttendanceCustom(models.Model):
    _name = 'hr.attendance.custom'
    _description = 'سجل الحضور والانصراف / Custom Attendance Record'
    _order = 'attendance_date desc, employee_id'

    employee_id = fields.Many2one(
        'hr.employee',
        string="الموظف / Employee",
        required=True,
        ondelete='cascade',
    )
    attendance_date = fields.Date(
        string="التاريخ / Date",
        required=True,
        default=fields.Date.context_today,
    )
    shift_config_id = fields.Many2one(
        'hr.shift.config',
        string="الوردية / Shift",
        required=True,
    )
    shift_type = fields.Selection(
        related='shift_config_id.shift_type',
        string="نوع الوردية / Shift Type",
        store=True,
        readonly=True,
    )

    # ── الوردية الأولى - تسجيل / Shift 1 Check-in/out ──
    shift1_check_in = fields.Datetime(
        string="تسجيل دخول الوردية 1 / Shift 1 Check-in",
    )
    shift1_check_out = fields.Datetime(
        string="تسجيل خروج الوردية 1 / Shift 1 Check-out",
    )

    # ── الوردية الثانية - تسجيل / Shift 2 Check-in/out ──
    shift2_check_in = fields.Datetime(
        string="تسجيل دخول الوردية 2 / Shift 2 Check-in",
    )
    shift2_check_out = fields.Datetime(
        string="تسجيل خروج الوردية 2 / Shift 2 Check-out",
    )

    # ── الخصومات والأعذار / Deductions & Excuses ──
    delay_deduction_amount = fields.Float(
        string="مبلغ خصم التأخير / Delay Deduction Amount",
        digits=(16, 2),
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    excuse_status = fields.Selection(
        selection=[
            ('no_excuse', 'بدون عذر / No Excuse'),
            ('approved_full', 'عذر مقبول - إلغاء الخصم / Excuse Approved - No Deduction'),
            ('approved_partial', 'عذر مقبول - خصم جزئي / Excuse Approved - Partial Deduction'),
        ],
        string="حالة العذر / Excuse Status",
        default='no_excuse',
    )
    custom_deduction_amount = fields.Float(
        string="خصم مخصص من المدير / Custom Deduction Override",
    )
    deduction_riyals = fields.Integer(
        string="الريالات المخصومة / Deducted Riyals",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    deduction_halalas = fields.Integer(
        string="الهللات المخصومة / Deducted Halalas",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )

    # ── الحالة / Status Fields ──
    shift1_status = fields.Selection(
        selection=[
            ('on_time', 'في الوقت / On Time'),
            ('late', 'متأخر / Late'),
            ('absent', 'غائب / Absent'),
        ],
        string="حالة الوردية 1 / Shift 1 Status",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    shift1_delay_minutes = fields.Integer(
        string="تأخير الوردية 1 (دقائق) / Shift 1 Delay (Minutes)",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    shift2_status = fields.Selection(
        selection=[
            ('on_time', 'في الوقت / On Time'),
            ('late', 'متأخر / Late'),
            ('absent', 'غائب / Absent'),
            ('na', 'غير مطبق / N/A'),
        ],
        string="حالة الوردية 2 / Shift 2 Status",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    shift2_delay_minutes = fields.Integer(
        string="تأخير الوردية 2 (دقائق) / Shift 2 Delay (Minutes)",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    overall_status = fields.Selection(
        selection=[
            ('present', 'حاضر / Present'),
            ('late', 'متأخر / Late'),
            ('absent', 'غائب / Absent'),
            ('partial', 'حضور جزئي / Partial'),
        ],
        string="الحالة العامة / Overall Status",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )
    total_worked_hours = fields.Float(
        string="إجمالي ساعات العمل / Total Worked Hours",
        compute='_compute_attendance_status',
        store=True,
        readonly=True,
    )

    # ── ملاحظات / Notes ──
    notes = fields.Text(
        string="ملاحظات / Notes",
    )

    # ── ربط مع hr.attendance الأساسي / Link to Standard Attendance ──
    hr_attendance_id = fields.Many2one(
        'hr.attendance',
        string="سجل الحضور الأساسي / Standard Attendance Record",
        readonly=True,
        help="ربط مع سجل hr.attendance لدعم أجهزة البصمة مستقبلاً / "
             "Link to hr.attendance for future biometric device integration",
    )

    @api.depends(
        'shift1_check_in', 'shift1_check_out',
        'shift2_check_in', 'shift2_check_out',
        'shift_config_id', 'shift_config_id.shift_type',
        'shift_config_id.shift1_start', 'shift_config_id.shift2_start',
        'shift_config_id.grace_period_minutes',
        'attendance_date',
        'excuse_status',
        'custom_deduction_amount',
        'employee_id.employee_salary',
    )
    def _compute_attendance_status(self):
        for rec in self:
            rec.shift1_status = 'absent'
            rec.shift1_delay_minutes = 0
            rec.shift2_status = 'na'
            rec.shift2_delay_minutes = 0
            rec.overall_status = 'absent'
            rec.total_worked_hours = 0.0
            rec.delay_deduction_amount = 0.0

            if not rec.shift_config_id or not rec.attendance_date:
                continue

            config = rec.shift_config_id
            grace_minutes = config.grace_period_minutes or 0

            # ── Shift 1 Status ──
            shift1_hours = 0.0
            if rec.shift1_check_in:
                # Build the expected start time for comparison
                expected_start = self._float_to_datetime(
                    rec.attendance_date, config.shift1_start
                )
                grace_deadline = expected_start + timedelta(minutes=grace_minutes)

                checkin_time = fields.Datetime.from_string(rec.shift1_check_in) if isinstance(rec.shift1_check_in, str) else rec.shift1_check_in

                if checkin_time <= grace_deadline:
                    rec.shift1_status = 'on_time'
                    rec.shift1_delay_minutes = 0
                else:
                    rec.shift1_status = 'late'
                    delay = (checkin_time - expected_start).total_seconds() / 60.0
                    rec.shift1_delay_minutes = int(round(delay))

                # Calculate worked hours for shift 1
                if rec.shift1_check_out:
                    checkout_time = fields.Datetime.from_string(rec.shift1_check_out) if isinstance(rec.shift1_check_out, str) else rec.shift1_check_out
                    shift1_hours = (checkout_time - checkin_time).total_seconds() / 3600.0
            else:
                rec.shift1_status = 'absent'
                rec.shift1_delay_minutes = 0

            # ── Shift 2 Status ──
            shift2_hours = 0.0
            if config.shift_type == 'double':
                if rec.shift2_check_in:
                    expected_start_2 = self._float_to_datetime(
                        rec.attendance_date, config.shift2_start
                    )
                    grace_deadline_2 = expected_start_2 + timedelta(minutes=grace_minutes)

                    checkin_time_2 = fields.Datetime.from_string(rec.shift2_check_in) if isinstance(rec.shift2_check_in, str) else rec.shift2_check_in

                    if checkin_time_2 <= grace_deadline_2:
                        rec.shift2_status = 'on_time'
                        rec.shift2_delay_minutes = 0
                    else:
                        rec.shift2_status = 'late'
                        delay_2 = (checkin_time_2 - expected_start_2).total_seconds() / 60.0
                        rec.shift2_delay_minutes = int(round(delay_2))

                    # Calculate worked hours for shift 2
                    if rec.shift2_check_out:
                        checkout_time_2 = fields.Datetime.from_string(rec.shift2_check_out) if isinstance(rec.shift2_check_out, str) else rec.shift2_check_out
                        shift2_hours = (checkout_time_2 - checkin_time_2).total_seconds() / 3600.0
                else:
                    rec.shift2_status = 'absent'
                    rec.shift2_delay_minutes = 0
            else:
                rec.shift2_status = 'na'

            # ── Total Worked Hours ──
            rec.total_worked_hours = round(shift1_hours + shift2_hours, 2)

            # ── Overall Status ──
            if config.shift_type == 'single':
                rec.overall_status = self._map_single_status(rec.shift1_status)
            else:
                rec.overall_status = self._map_double_status(
                    rec.shift1_status, rec.shift2_status
                )

            # ── Delay Deduction Amount ──
            total_delay_minutes = rec.shift1_delay_minutes + rec.shift2_delay_minutes
            
            # Safe calculation check for employee salary
            if rec.employee_id and rec.employee_id.employee_salary > 0:
                minute_rate = rec.employee_id.employee_salary / (240.0 * 60.0)
                initial_deduction = total_delay_minutes * minute_rate
                
                if rec.excuse_status == 'approved_full':
                    rec.delay_deduction_amount = 0.0
                elif rec.excuse_status == 'approved_partial':
                    rec.delay_deduction_amount = rec.custom_deduction_amount
                else:
                    rec.delay_deduction_amount = initial_deduction
            else:
                # If there's no salary, standard deduction is 0.0, but still allow custom overrides.
                if rec.excuse_status == 'approved_partial':
                    rec.delay_deduction_amount = rec.custom_deduction_amount
                else:
                    rec.delay_deduction_amount = 0.0

            if rec.delay_deduction_amount > 0:
                rec.deduction_riyals = int(rec.delay_deduction_amount)
                # Extract the decimal part and convert to exact Halalas
                rec.deduction_halalas = int(round((rec.delay_deduction_amount - rec.deduction_riyals) * 100))
            else:
                rec.deduction_riyals = 0
                rec.deduction_halalas = 0

    @staticmethod
    def _map_single_status(shift1_status):
        """Map single-shift status to overall status."""
        mapping = {
            'on_time': 'present',
            'late': 'late',
            'absent': 'absent',
        }
        return mapping.get(shift1_status, 'absent')

    @staticmethod
    def _map_double_status(shift1_status, shift2_status):
        """Map double-shift statuses to overall status."""
        if shift1_status == 'absent' and shift2_status == 'absent':
            return 'absent'
        if shift1_status == 'absent' or shift2_status == 'absent':
            return 'partial'
        if shift1_status == 'late' or shift2_status == 'late':
            return 'late'
        return 'present'

    @api.model
    def _float_to_datetime(self, date_val, float_time):
        """Convert a date and float time to UTC datetime taking Saudi Timezone (UTC+3) into account."""
        hours = int(float_time)
        minutes = int(round((float_time - hours) * 60))
        local_dt = datetime.combine(date_val, datetime.min.time()) + timedelta(hours=hours, minutes=minutes)
        # Subtract 3 hours from Saudi Local Time to get the correct UTC datetime for Odoo 18 comparison
        utc_dt = local_dt - timedelta(hours=3)
        return utc_dt

    def action_sync_to_hr_attendance(self):
        """
        Sync check-in/check-out to standard hr.attendance model.
        This allows future biometric fingerprint integrations that write
        to hr.attendance to be compatible with this custom module.
        """
        HrAttendance = self.env['hr.attendance']
        for rec in self:
            if not rec.shift1_check_in:
                continue

            # Determine the final check-out (last check-out of the day)
            final_check_out = False
            if rec.shift_config_id.shift_type == 'double' and rec.shift2_check_out:
                final_check_out = rec.shift2_check_out
            elif rec.shift1_check_out:
                final_check_out = rec.shift1_check_out

            vals = {
                'employee_id': rec.employee_id.id,
                'check_in': rec.shift1_check_in,
            }
            if final_check_out:
                vals['check_out'] = final_check_out

            if rec.hr_attendance_id:
                rec.hr_attendance_id.write(vals)
            else:
                attendance = HrAttendance.create(vals)
                rec.hr_attendance_id = attendance.id

        return True
