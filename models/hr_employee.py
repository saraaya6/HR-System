# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta
from datetime import date
import base64
import io
import json
import re
import logging
import requests

_logger = logging.getLogger(__name__)


class HrEmployeeInherit(models.Model):
    _inherit = 'hr.employee'

    # ──────────────────────────────────────────────────────────────
    # الصورة الشخصية / Profile Picture
    # ──────────────────────────────────────────────────────────────
    # Odoo hr.employee already has 'image_1920'. We keep it and use it in the view.

    # ──────────────────────────────────────────────────────────────
    # البيانات الشخصية / Personal Information
    # ──────────────────────────────────────────────────────────────
    employee_full_name_ar = fields.Char(
        string="الاسم الكامل بالعربي / Full Name (Arabic)",
        tracking=True,
    )
    employee_full_name_en = fields.Char(
        string="الاسم الكامل بالإنجليزي / Full Name (English)",
        tracking=True,
    )
    employee_phone = fields.Char(
        string="رقم الجوال / Phone Number",
        tracking=True,
    )
    employee_email = fields.Char(
        string="البريد الإلكتروني / Email Address",
        tracking=True,
    )
    employee_national_id_number = fields.Char(
        string="رقم الهوية / إقامة / National ID / Iqama Number",
        tracking=True,
    )
    employee_nationality = fields.Many2one(
        'res.country',
        string="الجنسية / Nationality",
        tracking=True,
    )
    employee_date_of_birth = fields.Date(
        string="تاريخ الميلاد / Date of Birth",
        tracking=True,
    )
    employee_gender = fields.Selection(
        selection=[
            ('male', 'ذكر / Male'),
            ('female', 'أنثى / Female'),
        ],
        string="الجنس / Gender",
        tracking=True,
    )
    employee_marital_status = fields.Selection(
        selection=[
            ('single', 'أعزب / Single'),
            ('married', 'متزوج / Married'),
            ('divorced', 'مطلق / Divorced'),
            ('widowed', 'أرمل / Widowed'),
        ],
        string="الحالة الاجتماعية / Marital Status",
        tracking=True,
    )
    employee_address = fields.Text(
        string="العنوان / Address",
        tracking=True,
    )

    # ──────────────────────────────────────────────────────────────
    # البيانات المهنية / Professional Information
    # ──────────────────────────────────────────────────────────────
    employee_job_title = fields.Char(
        string="المسمى الوظيفي / Job Title",
        tracking=True,
    )
    employee_department_name = fields.Char(
        string="القسم / Department",
        tracking=True,
    )
    employee_hire_date = fields.Date(
        string="تاريخ التعيين / Hiring Date",
        tracking=True,
    )
    employee_contract_type = fields.Selection(
        selection=[
            ('permanent', 'دائم / Permanent'),
            ('temporary', 'مؤقت / Temporary'),
            ('part_time', 'دوام جزئي / Part Time'),
        ],
        string="نوع العقد / Contract Type",
        tracking=True,
    )
    employee_salary = fields.Float(
        string="الراتب الشهري / Monthly Salary",
        tracking=True,
    )

    # ──────────────────────────────────────────────────────────────
    # مراقبة الإجازات والمباشرة / Leave & Resumption Tracking
    # ──────────────────────────────────────────────────────────────
    last_leave_start_date = fields.Date(
        string="تاريخ بداية آخر إجازة / Last Leave Start Date",
        tracking=True,
    )
    last_leave_end_date = fields.Date(
        string="تاريخ نهاية آخر إجازة / Last Leave End Date",
        tracking=True,
    )
    work_resumption_date = fields.Date(
        string="تاريخ مباشرة العمل / Work Resumption Date",
        tracking=True,
    )
    leave_notes = fields.Text(
        string="ملاحظات الإجازات والمباشرة / Leave & Onboarding Notes",
        tracking=True,
    )

    # ──────────────────────────────────────────────────────────────
    # المرفقات / Attachments (Binary Fields)
    # ──────────────────────────────────────────────────────────────
    national_id_file = fields.Binary(
        string="الهوية الوطنية / الإقامة (PDF) / National ID / Iqama (PDF)",
    )
    national_id_filename = fields.Char(
        string="اسم ملف الهوية / ID Filename",
    )
    signed_contract_file = fields.Binary(
        string="العقد الموقّع (PDF) / Signed Contract (PDF)",
    )
    signed_contract_filename = fields.Char(
        string="اسم ملف العقد / Contract Filename",
    )

    # ──────────────────────────────────────────────────────────────
    # التوقيع الإلكتروني / Electronic Signature
    # ──────────────────────────────────────────────────────────────
    employee_signature = fields.Binary(
        string="التوقيع الإلكتروني / Electronic Signature",
    )

    # ──────────────────────────────────────────────────────────────
    # بيانات السيرة الذاتية / CV Information
    # ──────────────────────────────────────────────────────────────
    cv_file = fields.Binary(
        string="ملف السيرة الذاتية (PDF) / CV File (PDF)",
    )
    cv_filename = fields.Char(
        string="اسم ملف السيرة الذاتية / CV Filename",
    )
    cv_objective = fields.Text(
        string="الهدف الوظيفي / Career Objective",
    )
    cv_education = fields.Text(
        string="المؤهلات العلمية / Education",
    )
    cv_experience = fields.Text(
        string="الخبرات العملية / Work Experience",
    )
    cv_skills = fields.Text(
        string="المهارات / Skills",
    )
    cv_certifications = fields.Text(
        string="الشهادات والدورات / Certifications & Courses",
    )
    cv_languages = fields.Text(
        string="اللغات / Languages",
    )
    cv_references = fields.Text(
        string="المراجع / References",
    )

    # ──────────────────────────────────────────────────────────────
    # مكافأة نهاية الخدمة / End of Service (EOS)
    # ──────────────────────────────────────────────────────────────
    eos_termination_date = fields.Date(
        string="تاريخ انتهاء الخدمة / Termination Date",
        tracking=True,
    )
    eos_termination_reason = fields.Selection(
        selection=[
            ('resignation', 'استقالة / Resignation'),
            ('termination', 'فصل من صاحب العمل / Termination by Employer'),
            ('contract_expiry', 'انتهاء العقد / Contract Expiry'),
        ],
        string="سبب انتهاء الخدمة / Reason of Termination",
        tracking=True,
    )
    eos_total_service_years = fields.Float(
        string="إجمالي سنوات الخدمة / Total Service Years",
        compute='_compute_eos_values',
        store=True,
        readonly=True,
    )
    eos_reward_amount = fields.Float(
        string="مبلغ مكافأة نهاية الخدمة / EOS Reward Amount",
        compute='_compute_eos_values',
        store=True,
        readonly=True,
    )
    eos_notes = fields.Text(
        string="ملاحظات نهاية الخدمة / EOS Notes",
        compute='_compute_eos_values',
        store=True,
        readonly=True,
    )

    # ──────────────────────────────────────────────────────────────
    # حساب مكافأة نهاية الخدمة / EOS Calculation
    # ──────────────────────────────────────────────────────────────
    @api.depends('employee_hire_date', 'eos_termination_date',
                 'eos_termination_reason', 'employee_salary')
    def _compute_eos_values(self):
        for employee in self:
            employee.eos_total_service_years = 0.0
            employee.eos_reward_amount = 0.0
            employee.eos_notes = ''

            if not employee.employee_hire_date or not employee.eos_termination_date:
                continue
            if not employee.eos_termination_reason:
                continue
            if not employee.employee_salary or employee.employee_salary <= 0:
                employee.eos_notes = 'يرجى إدخال الراتب الشهري / Please enter monthly salary'
                continue
            if employee.eos_termination_date < employee.employee_hire_date:
                employee.eos_notes = 'تاريخ الانتهاء يجب أن يكون بعد تاريخ التعيين / Termination date must be after hire date'
                continue

            reward, years, notes = employee._calculate_eos_reward(
                hire_date=employee.employee_hire_date,
                termination_date=employee.eos_termination_date,
                monthly_salary=employee.employee_salary,
                termination_reason=employee.eos_termination_reason,
            )
            employee.eos_total_service_years = years
            employee.eos_reward_amount = reward
            employee.eos_notes = notes

    def _calculate_eos_reward(self, hire_date, termination_date, monthly_salary, termination_reason):
        """
        Calculate End of Service reward based on Saudi Labor Law.

        Saudi Labor Law EOS Calculation Rules:
        ───────────────────────────────────────
        Base Reward Calculation:
          - First 5 years: (1/2) month salary × number of years
          - Beyond 5 years: (1) full month salary × number of additional years
          - Fractions of a year are calculated proportionally.

        Adjustment by Termination Reason:
        ─────────────────────────────────
        1. Termination by Employer (فصل) or Contract Expiry (انتهاء العقد):
           → Full reward (100%) regardless of service length.

        2. Resignation (استقالة):
           → Less than 2 years: No reward (0%).
           → 2 to 5 years: One-third (1/3) of the reward.
           → 5 to 10 years: Two-thirds (2/3) of the reward.
           → More than 10 years: Full reward (100%).

        Returns:
            tuple: (reward_amount, total_years, notes_string)
        """
        # Calculate total service duration in years (precise)
        total_days = (termination_date - hire_date).days
        total_years = total_days / 365.25
        total_years = round(total_years, 4)

        if total_years <= 0:
            return (0.0, 0.0, 'لا توجد فترة خدمة / No service period')

        # ── Step 1: Calculate base reward ──
        base_reward = 0.0
        notes_parts = []

        if total_years <= 5:
            # First 5 years: half month per year
            base_reward = (monthly_salary / 2.0) * total_years
            notes_parts.append(
                f"المكافأة الأساسية: نصف شهر × {total_years:.2f} سنة = {base_reward:.2f} ريال\n"
                f"Base reward: Half month × {total_years:.2f} years = {base_reward:.2f} SAR"
            )
        else:
            # First 5 years at half month
            reward_first_5 = (monthly_salary / 2.0) * 5.0
            # Remaining years at full month
            remaining_years = total_years - 5.0
            reward_remaining = monthly_salary * remaining_years
            base_reward = reward_first_5 + reward_remaining
            notes_parts.append(
                f"مكافأة أول 5 سنوات: نصف شهر × 5 = {reward_first_5:.2f} ريال\n"
                f"First 5 years reward: Half month × 5 = {reward_first_5:.2f} SAR\n"
                f"مكافأة باقي السنوات: شهر كامل × {remaining_years:.2f} = {reward_remaining:.2f} ريال\n"
                f"Remaining years reward: Full month × {remaining_years:.2f} = {reward_remaining:.2f} SAR\n"
                f"إجمالي المكافأة الأساسية / Total base reward = {base_reward:.2f} SAR"
            )

        # ── Step 2: Apply percentage based on termination reason ──
        final_reward = 0.0
        percentage = 0.0

        if termination_reason in ('termination', 'contract_expiry'):
            # Employer termination or contract expiry: full reward
            percentage = 100.0
            final_reward = base_reward
            reason_text = (
                'فصل من صاحب العمل / Termination by Employer'
                if termination_reason == 'termination'
                else 'انتهاء العقد / Contract Expiry'
            )
            notes_parts.append(
                f"\nسبب الإنهاء: {reason_text}\n"
                f"النسبة المستحقة: 100%\n"
                f"Percentage applied: 100%"
            )

        elif termination_reason == 'resignation':
            if total_years < 2:
                percentage = 0.0
                final_reward = 0.0
                notes_parts.append(
                    "\nسبب الإنهاء: استقالة / Resignation\n"
                    "الخدمة أقل من سنتين: لا تستحق مكافأة (0%)\n"
                    "Service less than 2 years: No reward (0%)"
                )
            elif total_years < 5:
                percentage = 33.33
                final_reward = base_reward * (1.0 / 3.0)
                notes_parts.append(
                    "\nسبب الإنهاء: استقالة / Resignation\n"
                    f"الخدمة من 2 إلى 5 سنوات: ثلث المكافأة (33.33%)\n"
                    f"Service 2-5 years: One-third of reward (33.33%)\n"
                    f"المبلغ بعد الخصم / Amount after deduction = {final_reward:.2f} SAR"
                )
            elif total_years < 10:
                percentage = 66.67
                final_reward = base_reward * (2.0 / 3.0)
                notes_parts.append(
                    "\nسبب الإنهاء: استقالة / Resignation\n"
                    f"الخدمة من 5 إلى 10 سنوات: ثلثي المكافأة (66.67%)\n"
                    f"Service 5-10 years: Two-thirds of reward (66.67%)\n"
                    f"المبلغ بعد الخصم / Amount after deduction = {final_reward:.2f} SAR"
                )
            else:
                percentage = 100.0
                final_reward = base_reward
                notes_parts.append(
                    "\nسبب الإنهاء: استقالة / Resignation\n"
                    "الخدمة أكثر من 10 سنوات: المكافأة كاملة (100%)\n"
                    "Service over 10 years: Full reward (100%)"
                )

        final_reward = round(final_reward, 2)

        notes_parts.insert(0,
            f"═══ تفاصيل حساب مكافأة نهاية الخدمة / EOS Calculation Details ═══\n"
            f"الراتب الشهري / Monthly Salary: {monthly_salary:.2f} SAR\n"
            f"مدة الخدمة / Service Duration: {total_years:.2f} سنة / years\n"
        )
        notes_parts.append(
            f"\n══════════════════════════════════════\n"
            f"المبلغ النهائي المستحق / Final Reward Amount: {final_reward:.2f} ريال / SAR"
        )

        notes = "\n".join(notes_parts)
        return (final_reward, total_years, notes)

    # ──────────────────────────────────────────────────────────────
    # زر حساب المكافأة / Compute EOS Button
    # ──────────────────────────────────────────────────────────────
    def action_compute_eos(self):
        """Button action to recompute EOS values."""
        self._compute_eos_values()
        return True

    # ──────────────────────────────────────────────────────────────
    # طباعة السيرة الذاتية / Print CV
    # ──────────────────────────────────────────────────────────────
    def action_print_cv(self):
        """Print employee CV report."""
        return self.env.ref(
            'saudi_hr_system.action_report_employee_cv'
        ).report_action(self)

    # ──────────────────────────────────────────────────────────────
    # تحليل السيرة الذاتية بالذكاء الاصطناعي / AI CV Parsing
    # ──────────────────────────────────────────────────────────────
    def action_parse_cv_ai(self):
        """
        Extracts raw text from the uploaded PDF binary and processes it.
        If an OpenAI API key is configured in 'saudi_hr_system.openai_api_key', it uses the LLM to parse it into JSON.
        Otherwise, it falls back to a smart text-matching logic using Regex.
        """
        for employee in self:
            if not employee.cv_file:
                raise ValidationError(_("الرجاء رفع ملف السيرة الذاتية أولاً / Please upload a CV file first."))

            try:
                # 1. Decode base64 to binary
                file_content = base64.b64decode(employee.cv_file)
                
                # 2. Extract text using PyPDF2 or fallback
                extracted_text = ""
                try:
                    import PyPDF2
                    pdf_file = io.BytesIO(file_content)
                    reader = PyPDF2.PdfReader(pdf_file)
                    for page in reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            extracted_text += page_text + "\n"
                except Exception as e:
                    # Fallback robust string extraction if PyPDF2 is unavailable
                    _logger.warning(f"PyPDF2 extraction failed, using fallback: {e}")
                    extracted_text = re.sub(r'[^\x20-\x7E\x0A\x0D]', '', file_content.decode('utf-8', errors='ignore'))
                    
                if not extracted_text.strip():
                    raise ValidationError(_("لم يتم العثور على نصوص قابلة للقراءة في الملف / No readable text found in the file."))

                # 3. Check for API key in ir.config_parameter
                api_key = self.env['ir.config_parameter'].sudo().get_param('saudi_hr_system.openai_api_key')
                
                parsed_data = {}
                
                if api_key:
                    # 4A. Call External API (e.g., OpenAI)
                    headers = {
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    }
                    prompt = f"""
                    You are an expert HR CV parser. Extract the following from the CV text and return ONLY valid JSON:
                    {{
                        "employee_full_name_ar": "Arabic Name (if found)",
                        "employee_full_name_en": "English Name",
                        "employee_phone": "Phone number",
                        "employee_email": "Email address",
                        "cv_objective": "Career Objective",
                        "cv_education": "Education details",
                        "cv_experience": "Work Experience",
                        "cv_skills": "Skills list",
                        "cv_certifications": "Certifications",
                        "cv_languages": "Languages known"
                    }}
                    CV Text:
                    {extracted_text[:3000]}
                    """
                    try:
                        response = requests.post(
                            "https://api.openai.com/v1/chat/completions",
                            headers=headers,
                            json={
                                "model": "gpt-3.5-turbo",
                                "messages": [{"role": "user", "content": prompt}],
                                "temperature": 0.2
                            },
                            timeout=15
                        )
                        if response.status_code == 200:
                            content = response.json().get('choices', [{}])[0].get('message', {}).get('content', '{}')
                            # Clean markdown if present
                            content = re.sub(r'```json|```', '', content).strip()
                            parsed_data = json.loads(content)
                    except Exception as e:
                        _logger.warning(f"AI API Parse failed: {e}")
                        
                # 4B. Fallback Smart Regex/Keyword Matching if no API key or API failed
                if not parsed_data:
                    lines = [line.strip() for line in extracted_text.split('\n') if line.strip()]
                    parsed_data['employee_full_name_en'] = lines[0] if lines else ''
                    
                    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', extracted_text)
                    phones = re.findall(r'\+?[\d\s\-\(\)]{8,15}', extracted_text)
                    
                    parsed_data['employee_email'] = emails[0] if emails else ''
                    valid_phones = [p for p in phones if len(re.sub(r'\D', '', p)) >= 9]
                    parsed_data['employee_phone'] = valid_phones[0] if valid_phones else ''
                    
                    # Define sections mapping
                    sections = {
                        'cv_objective': r'(objective|summary|الهدف الوظيفي|ملخص)',
                        'cv_education': r'(education|academic|التعليم|المؤهلات العلمية)',
                        'cv_experience': r'(experience|employment|work history|الخبرة|الخبرات)',
                        'cv_skills': r'(skills|technologies|المهارات)',
                        'cv_certifications': r'(certifications|courses|الشهادات|الدورات)',
                        'cv_languages': r'(languages|اللغات)'
                    }
                    
                    # Split text by common section headers
                    section_pattern = re.compile(r'^(?P<header>' + '|'.join(sections.values()) + r')\s*[:\n\-]', re.IGNORECASE | re.MULTILINE)
                    matches = list(section_pattern.finditer(extracted_text))
                    
                    for i, match in enumerate(matches):
                        header = match.group('header').lower()
                        start_pos = match.end()
                        end_pos = matches[i+1].start() if i + 1 < len(matches) else len(extracted_text)
                        
                        section_content = extracted_text[start_pos:end_pos].strip()
                        
                        # Map back to field
                        for field, regex in sections.items():
                            if re.search(regex, header, re.IGNORECASE):
                                existing = parsed_data.get(field, '')
                                parsed_data[field] = (existing + "\n\n" + section_content).strip()
                                break

                # 5. Write extracted data to the record directly
                final_data = {k: v for k, v in parsed_data.items() if hasattr(employee, k) and v}
                if final_data:
                    employee.write(final_data)
                
            except Exception as e:
                raise ValidationError(_("فشل في تحليل الملف. تأكد من أن الملف بصيغة صالحة. / Failed to parse file. Ensure it is a valid format.\nError: %s") % str(e))
