from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import datetime
from .models import Event, Enrollment, EventOperation, Item, ItemOperation, SupportRequest
from .utils import EventCalendar

def index(request):
    today = datetime.today()
    all_active_events = Event.objects.filter(private = False, timestamp__gte = today)

    eve_cal = EventCalendar(today.year, today.month)
    html_cal = eve_cal.formatmonth(all_active_events, withyear=True)

    context = {
        "list_of_events": all_active_events,
        "cal": html_cal
    }
    
    return render(request, "oneworld/calendar.html", context)

    

def home(request):
    today = datetime.today

    return render(request, "oneworld/home.html")

def schedule(request):
    pass

def signup(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "oneworld/signup.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "oneworld/signup.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("home"))
    else:
        return render(request, "oneworld/signup.html")

def signin(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("home"))
        else:
            return render(request, "oneworld/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "oneworld/login.html")

def signout(request):
    logout(request)
    return HttpResponseRedirect(reverse("home"))

def events(request):
    #volunteer
    if request.method == "POST":
        try:
            event_id = request.POST["event_id"]
            event = Event.objects.get(id = event_id)
            events_exists = Enrollment.objects.get(event = event, user = request.user)

            if events_exists is None:
                enrollment = Enrollment(event = event, user = request.user)
                enrollment.save()
        except:
            return render(request, "oneworld/events.html", {
                "message": "Could not create enrollment for event"
            })

    today = datetime.today()                                     #greater than equal to
    all_events = Event.objects.filter(private = False, timestamp__gte = today)
    return render(request, "oneworld/events.html", {
        "all_events": all_events
    })

def apply_enrollment(request):
    try:
        event_id = request.POST["event_id"]

        try:
            event = Event.objects.get(id = event_id)
        except:
            return HttpResponseRedirect(reverse("events"))

        try:
            enrollment_exists = Enrollment.objects.get(event = event, user = request.user)

            if enrollment_exists.status == "Confirmed" or enrollment_exists.status == "In Line":
                return HttpResponseRedirect(reverse("event_details", {"event_id" : event_id}))
            
            enrollment = enrollment_exists
        except:
            enrollment = Enrollment(event = event, user = request.user)

        enrollment_count = Enrollment.objects.filter(event = event, status = "confirmed").count()

        if event.number_of_volunteers > enrollment_count:
            enrollment.status = "confirmed"
        else:
            enrollment.status = "in line"

        enrollment.my_type = request.POST["type"]

        enrollment.save()

        return HttpResponseRedirect(reverse("event_details", {"event_id" : event_id}))

    except:
        return render(request, "oneworld/events.html", {
            "message": "Could not create enrollment for event"
        })

def cancel_enrollment(request):
    try:
        event_id = request.POST["event_id"]

        try:
            event = Event.objects.get(id = event_id)
        except:
            return HttpResponseRedirect(reverse("events"))

        try:
            enrollment = Enrollment.objects.get(event = event, user = request.user)
            enrollment.status = "cancelled"
            enrollment.save()
        except:
            pass 

        enrollment_count = Enrollment.objects.filter(event = event, status = "confirmed").count()

        if event.number_of_volunteers > enrollment_count:
            status = "confirmed"
        else:
            status = "in line"

        enrollments = Enrollment.objects.filter(event = event, status = "in line").order_by("date_created")

        elligible_enrollment = enrollments[0]

        elligible_enrollment.status = status
        elligible_enrollment.save()

        return HttpResponseRedirect(reverse("event_details", {"event_id" : event_id}))

    except:
        return render(request, "oneworld/events.html", {
            "message": "Could not cancel enrollment for event"
        })

def event_details(request, id):
    target_event = Event.objects.get(id = id) # TODO
    if target_event == None:
        pass # go to error page
    try:
        enrollment = Enrollment.objects.get(event = target_event, user = request.user)
    except:
        enrollment = None

    if enrollment == None:
        status = ""
    else:
        status = enrollment.status 

    return render(request, "oneworld/event_details.html", {
        "event": target_event,
        "enrollment": enrollment,
        "status": status
    })

def add_inventory(request):
    user = request.user
    operation_type = "ADD"
    item_id = request.POST["item_id"]
    item_qty = request.POST["item_qty"]

    item = Item.objects.get(id = item_id)
    
    item_operation = ItemOperation(type = operation_type, item = item, user = user, qty = item_qty)
    item_operation.save()

    event_id = request.POST["event_id"]
    if event_id is not None and event_id != "None":
        event = Event.objects.get(id = event_id)
        event_operation = EventOperation(event = event, operation = item_operation)
        event_operation.save()

    item.availible_qty += int(item_qty)
    item.save()

def remove_inventory(request):
    user = request.user
    operation_type = "ADD"
    item_id = request.POST["item_id"]
    item_qty = request.POST["item_qty"]

    try:
        item = Item.objects.get(id = item_id)
    except:
        return HttpResponseRedirect(reverse("events"))
    
    item_operation = ItemOperation(type = operation_type, item = item, user = user, quantity = item_qty)
    item_operation.save()

    event_id = request.POST["event_id"]
    if event_id is not None:
        event = Event.objects.get(id = event_id)
        event_operation = EventOperation(event = event, operation = item_operation)
        event_operation.save()

    if item.quantity < item_qty:
        return HttpResponseRedirect(reverse(""))

    item.quantity -= item_qty
    item.save()

def my_enrollments(request):
    today = datetime.now()
    events = Event.objects.filter(timestamp__gte = today)
    enrollments = Enrollment.objects.filter(user = request.user)
    my_events = []

    for enrollment in enrollments:
        if enrollment.event in events:
            my_events.append(enrollment)

    return render(request, "oneworld/enrollments.html", {
        "enrollments": enrollments,
        "events": my_events
    })

def donate(request, event_id = None):
    if request.method == "POST":
        print("Inside POST")
        try:
            add_inventory(request)
            print("Inventory Added")
            if request.POST["event_id"] == "None" or request.POST["event_id"] is None:
                print("Inside event id check 1")
                return HttpResponseRedirect(reverse("home"))
            else:
                print("Inside event id check 2")
                return HttpResponseRedirect(reverse("event_details", kwargs = {"id": request.POST["event_id"]}))
        except Exception as error:
            print(f"Error:\n{error}")
            return HttpResponseRedirect(reverse("donate"))

    else:
        items = Item.objects.all()
        return render(request, "oneworld/donate.html", {
            "user": request.user,
            "items": items,
            "event_id": event_id,
        })

def request_support(request):
    if request.user.is_superuser:
        context = {
            "user": request.user,
            "requests": SupportRequest.objects.filter(status = "pending"),
            "is_list": True 
        }
    else:
        context = {
            "user": request.user,
            "requests": SupportRequest.objects.filter(user = request.user),
            "is_list": True
        }

    return render(request, "oneworld/find_support.html", context)

def request_submit(request):
    if request.method == "POST":
        try:
            my_request = SupportRequest(
                user = request.user, 
                title = request.POST["title"], 
                desc = request.POST["desc"], 
                status = "pending")

            my_request.save()

            return HttpResponseRedirect(reverse("support"))

        except:
            return HttpResponseRedirect(reverse("request"))

    else:
        if request.user.is_superuser:
            context = {
                "user": request.user,
                "requests": SupportRequest.objects.filter(status = "pending")
            }
        else:
            context = {"user": request.user}

        return render(request, "oneworld/find_support.html", context)

def resolve_request(request):
    user = request.user
    id = request.POST["id"]

    try:
        ticket = SupportRequest.objects.get(id = id)
    except:
        return HttpResponseRedirect(reverse("request"))

    ticket.status = "resolved"
    ticket.save()

    return HttpResponseRedirect(reverse("support"))

def decline_request(request):
    user = request.user
    id = request.POST["id"]

    try:
        ticket = SupportRequest.objects.get(id = id)
    except:
        return HttpResponseRedirect(reverse("request"))

    ticket.status = "declined"
    ticket.save()

    return HttpResponseRedirect(reverse("support"))

def apply_delivery(request):
    user = request.user
    id = request.POST["id"]

    delivery_enrollment = Enrollment.objects.get(id)
    delivery_enrollment.completion = True
    return HttpResponseRedirect(reverse("enrollments"))

# event calendar TODO
# request TODO
# main volunteer page TODO
# css