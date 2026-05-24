import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

def send_alert(
    sender_email,
    sender_password,
    receiver_email,
    nb_errors,
    top_errors
):
    # -----------------------------------------------
    # CONSTRUIRE LE CONTENU DE L'EMAIL
    # -----------------------------------------------
    subject = f"🚨 Smart Log Analyzer — {nb_errors} erreurs détectées"

    # Corps de l'email en HTML
    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; padding: 20px;">

        <h2 style="color: #EF4444;">🚨 Alerte Log Analyzer</h2>
        <p>Une analyse automatique a détecté un niveau d'erreurs élevé.</p>

        <table style="border-collapse: collapse; width: 100%;">
            <tr style="background: #FEE2E2;">
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Date</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{datetime.now().strftime("%d/%m/%Y %H:%M")}</td>
            </tr>
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Total erreurs</b></td>
                <td style="padding: 10px; border: 1px solid #ddd; color: #EF4444;"><b>{nb_errors}</b></td>
            </tr>
        </table>

        <h3 style="margin-top: 20px;">🔁 Erreurs les plus fréquentes :</h3>
        <ul>
            {"".join(f"<li><b>{msg}</b> — {count}x</li>" for msg, count in top_errors.items())}
        </ul>

        <p style="color: #6B7280; font-size: 12px; margin-top: 30px;">
            Envoyé automatiquement par Smart Log Analyzer
        </p>

    </body>
    </html>
    """

    # -----------------------------------------------
    # CONSTRUIRE ET ENVOYER L'EMAIL
    # -----------------------------------------------
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = sender_email
    msg["To"]      = receiver_email
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        return True
    except Exception as e:
        return str(e)