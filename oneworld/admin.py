from django.contrib import admin
from .models import Event, Enrollment, ItemOperation, Item, SupportRequest

admin.site.register(Event)
admin.site.register(Enrollment)
admin.site.register(Item)
admin.site.register(ItemOperation)
admin.site.register(SupportRequest)