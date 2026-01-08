#celery -A finesauces_project worker --loglevel=info -P solo
#to start celery open new terminal->celery -A finesauces_project worker -l info
from celery import shared_task
from django.core.mail import send_mail
from . models import Order
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from io import BytesIO
import weasyprint

@shared_task
def order_created(order_id):
    order=Order.objects.get(id=order_id)
    subject=f'Order nr . {order.id}'
    message=f'Dear {order.first_name}, \n\n'\
            f'Your Order was successfully created. \n'\
            f'Your Order Id is [sample] {order.id}\n'
    email=EmailMessage(
        subject,
        message,
        #'karnadurgesh70@gmail.com',
        settings.EMAIL_HOST_USER,
        [order.email]
    )
    #generate_pdf
    html=render_to_string('pdf.html',{'order':order})
    out=BytesIO()
    stylesheets=[weasyprint.CSS(settings.STATIC_ROOT / 'css/pdf.css')]
    weasyprint.HTML(string=html).write_pdf(out,stylesheets=stylesheets)

    email.attach(f'Order_{order.id}.pdf',
                out.getvalue(),
                'application/pdf'

    )
    email.send()

@shared_task
def status_change_notification(order_id):
    order=Order.objects.get(id=order_id)
    subject=f'Order nr. {order.id}'
    message=f'Dear {order.first_name}, \n\n'\
            f'Your Order was successfully created. \n'\
            f'Your Order id {order.id} status is {order.status}'
    mail_sent=send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [order.email]
    )
    return mail_sent