from typing import Optional
from app.core.config import settings


class EmailService:
    @staticmethod
    def send(to: str, subject: str, content: str):
        if not settings.SMTP_HOST or not settings.SMTP_USER:
            print(f"[Email Mock] To: {to}, Subject: {subject}")
            return True
        import smtplib
        from email.mime.text import MIMEText
        msg = MIMEText(content, "html", "utf-8")
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
        msg["To"] = to
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(msg["From"], [to], msg.as_string())
            return True
        except Exception as e:
            print(f"[Email Error] {e}")
            return False

    @staticmethod
    def send_registration_confirmation(to: str, event_name: str, customer_name: str) -> bool:
        return EmailService.send(to, f"报名确认 - {event_name}", f"""
        <h2>报名确认通知</h2>
        <p>尊敬的 {customer_name}，您好！</p>
        <p>您已成功报名活动：<strong>{event_name}</strong></p>
        <p>请留意活动时间和地点，准时参加。</p>
        <p>粤教智能服务平台</p>
        """)

    @staticmethod
    def send_alert_notification(to: str, student_name: str, risk_level: str) -> bool:
        return EmailService.send(to, f"心理预警通知 - {student_name}", f"""
        <h2>心理预警通知</h2>
        <p>学生 <strong>{student_name}</strong> 触发 {risk_level} 风险预警。</p>
        <p>请及时关注和处理。</p>
        <p>粤教智能服务平台</p>
        """)

    @staticmethod
    def send_leave_notification(to: str, student_name: str, status: str, comment: Optional[str] = None) -> bool:
        return EmailService.send(to, "请假审批结果通知", f"""
        <h2>请假审批结果</h2>
        <p>您的请假申请已 <strong>{status}</strong></p>
        {f"<p>审批意见：{comment}</p>" if comment else ""}
        <p>粤教智能服务平台</p>
        """)

    @staticmethod
    def send_verification_code(to: str, code: str) -> bool:
        return EmailService.send(to, "验证码 - 粤教智能服务平台", f"""
        <h2>邮箱验证</h2>
        <p>您的验证码是：<strong style="font-size:28px">{code}</strong></p>
        <p>验证码有效期为10分钟，请勿泄露给他人。</p>
        <p>粤教智能服务平台</p>
        """)
