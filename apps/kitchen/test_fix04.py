from datetime import timedelta
from uuid import uuid4

from django.test import TestCase
from django.utils import timezone

from apps.orders.models import ChiTietOrder
from apps.orders.services import send_items

from .tests import Scenario


class KitchenLineIdentity(Scenario, TestCase):
    def test_uc12_same_dish_two_batches_on_page_and_fragment(self):
        self.setup_order()
        second = send_items(self.waiter, self.order.pk, str(uuid4()), self.items)['lines'][0]
        sent = timezone.localtime().replace(hour=18, minute=25, second=0, microsecond=0)
        ChiTietOrder.objects.filter(pk=self.line).update(thoi_gian_goi=sent)
        ChiTietOrder.objects.filter(pk=second).update(thoi_gian_goi=sent + timedelta(minutes=2))
        self.client.force_login(self.cook)
        for state in ('CHO', 'DANG_LAM', 'XONG'):
            finished = sent + timedelta(minutes=5) if state == 'XONG' else None
            ChiTietOrder.objects.filter(pk__in=[self.line, second]).update(
                trang_thai=state, thoi_gian_hoan_tat=finished,
            )
            for path in ('/kitchen/', '/kitchen/?fragment=1'):
                with self.subTest(state=state, path=path):
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200)
                    html = response.content.decode()
                    for pk, hour in [(self.line, '18:25'), (second, '18:27')]:
                        card = html.split(f'<article class="mh20-tk" data-line="{pk}"')[1].split('</article>')[0]
                        self.assertIn(f'Dòng #{pk}', card)
                        self.assertIn('Gửi ', card)
                        self.assertIn(f'>{hour}</time>', card)
                        if finished:
                            self.assertIn('Xong 18:30', card)
