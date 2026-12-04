"""Create the three test accounts and a little sample data. Safe to run on every deploy."""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from cleaning.models import STATUS_FLOW, RequestItem, Service, ServiceRequest

ACCOUNTS = [
    ("testaccountadmin@gmail.com", "123456admin", "Test Admin", User.Role.ADMIN),
    ("testaccountstaff@gmail.com", "123456staff", "Test Staff", User.Role.STAFF),
    ("testaccountcustomer@gmail.com", "123456customer", "Test Customer", User.Role.CUSTOMER),
]

SERVICES = [
    ("Basic Clean", "Surface clean of upper, midsole and laces.", "350.00"),
    ("Deep Clean", "Full wash, deodorize and dry.", "550.00"),
    ("Suede / Nubuck Care", "Specialist brush-and-treat for suede.", "650.00"),
    ("Sole Unyellowing", "Restores yellowed soles.", "450.00"),
]


class Command(BaseCommand):
    help = "Seed test accounts, services and sample requests (idempotent)."

    @transaction.atomic
    def handle(self, *args, **opts):
        users = {}
        for email, pw, name, role in ACCOUNTS:
            u, created = User.objects.get_or_create(email=email, defaults={"full_name": name, "role": role})
            if created:
                u.set_password(pw)
                u.save()
            users[role] = u
        services = []
        for name, desc, price in SERVICES:
            s, _ = Service.objects.get_or_create(service_name=name, defaults={"description": desc, "base_price": Decimal(price)})
            services.append(s)

        customer = users[User.Role.CUSTOMER]
        if ServiceRequest.objects.filter(user=customer).exists():
            self.stdout.write("Sample requests already exist; skipped.")
            return
        staff = users[User.Role.STAFF]
        plan = [
            (ServiceRequest.Status.PENDING, "Nike", "White", services[0], 1),
            (ServiceRequest.Status.RECEIVED, "Adidas", "Black", services[1], 2),
            (ServiceRequest.Status.CLEANING, "Vans", "Checkered", services[2], 1),
            (ServiceRequest.Status.READY, "Converse", "Red", services[3], 1),
        ]
        order = STATUS_FLOW
        for status, brand, color, svc, qty in plan:
            r = ServiceRequest.objects.create(user=customer)
            RequestItem.objects.create(request=r, service=svc, shoe_brand=brand, shoe_color=color, quantity=qty, unit_price=svc.base_price)
            r.recalc_total()
            r.log(customer, "", "PENDING")
            prev = "PENDING"
            for nxt in order[1: order.index(status) + 1]:
                r.log(staff, prev, nxt)
                prev = nxt
            r.status = status
            r.save(update_fields=["status"])
        self.stdout.write(self.style.SUCCESS("Seeded demo data."))