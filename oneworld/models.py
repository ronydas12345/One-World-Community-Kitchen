from django.contrib.auth.models import User
from django.db import models

EVENT_TYPES = (
    ("pickup", "PICKUP"),
    ("deliver", "DELIVER"),
    ("other", "OTHER")
)

class Item(models.Model):
    name = models.CharField(max_length = 64)
    active = models.BooleanField(default = True)
    availible_qty = models.IntegerField()
    unit = models.CharField(default = "lbs", max_length = 30)

    date_created = models.DateTimeField(auto_now_add = True)
    date_modified = models.DateTimeField(auto_now = True)

    def __str__(self):
        return str(self.name) + ": " + str(self.availible_qty) + " " + str(self.unit)

class ItemOperation(models.Model):
    item = models.ForeignKey(Item, on_delete = models.CASCADE)
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    type = models.CharField(max_length = 20, default = "ADD")
    qty = models.IntegerField()

    date_created = models.DateTimeField(auto_now_add = True)
    date_modified = models.DateTimeField(auto_now = True)

class Event(models.Model):
    title = models.CharField(max_length = 30)
    event_type = models.CharField(max_length = 7)
    timestamp = models.DateTimeField()
    end_time = models.DateTimeField()
    number_of_volunteers = models.IntegerField() # volunteers needed
    address = models.CharField(max_length = 164)
    private = models.BooleanField()

    date_created = models.DateTimeField(auto_now_add = True)
    date_modified = models.DateTimeField(auto_now = True)


    def __str__(self):
        if self.number_of_volunteers != 1:
            return f"{self.title}: {self.number_of_volunteers} volunteers"
        else:
            return f"{self.title}: 1 volunteer"

class EventOperation(models.Model):
    event = models.ForeignKey(Event, on_delete = models.CASCADE)
    operation = models.ForeignKey(ItemOperation, on_delete = models.CASCADE)

class Enrollment(models.Model):
    event = models.ForeignKey(Event, on_delete = models.CASCADE)
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    my_type = models.CharField(max_length = 7, default = "Cook")
    completion = models.BooleanField(default = False)
    status = models.CharField(max_length = 15, default = "Confirmed")

    date_created = models.DateTimeField(auto_now_add = True)
    date_modified = models.DateTimeField(auto_now = True)


    def __str__(self):
        return f"{self.user} enrolled in {self.event}"

STATUS_TYPES = (
    ("resolved", "RESOLVED"),
    ("declined", "DECLINED"),
    ("pending", "PENDING"),
)

class SupportRequest(models.Model):
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    title = models.CharField(max_length = 25, default = "")
    desc = models.TextField(blank = True, default = "")
    deliver = models.BooleanField(default = False)
    status = models.CharField(max_length = 8, default = "pending")
    
    date_created = models.DateTimeField(auto_now_add = True)
    date_modified = models.DateTimeField(auto_now = True)

    def __str__(self):
        return f"{self.user}: {self.title} ({self.date_created})"
    
