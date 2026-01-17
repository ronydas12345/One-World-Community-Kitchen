from datetime import datetime, timedelta
from calendar import HTMLCalendar
from django.urls import reverse
from .models import Event

class EventCalendar(HTMLCalendar):

    def __init__(self, year=None, month=None):
        self.year = year
        self.month = month
        super(EventCalendar, self).__init__()

    def formatmonth(self, list_of_events, withyear=True, **kwargs):
        cal = "<table class = 'calendar'>\n"
        cal += self.formatmonthname(self.year, self.month, withyear=withyear) + "\n"
        cal += self.formatweekheader() + "\n"
        for week in self.monthdays2calendar(self.year, self.month):
            cal += self.eveformatweek(week, list_of_events)
        cal += "</table>\n"
        return cal

    def eveformatweek(self, theweek, list_of_events):
        week = ''

        print("WEEK {}".format(theweek))
        week += "<tr>"
        for d, weekday in theweek:
            week += self.formatday(d, list_of_events)
        week += "</tr>"

        return week

    def formatday(self, day, list_of_events):
        print(day)
        todays_event = Event.objects.filter(timestamp__day = day)

        print("TODAY'S day {}".format(day))
        print("TODAY'S events {}".format(todays_event))

        ev = ''
        for event in todays_event:
            ev_url = reverse("event_details", args = (event.id,))
            ev += "<li>"
            ev += "<a href='{}'>".format(ev_url)
            ev += event.title
            ev += "</a>"
            ev += "</li>"

        if day == 0:
            return "<td></td>"

        daystr = '<td>'
        daystr += '<span class="date">'
        daystr += day.__str__()
        daystr += "<ul>"
        daystr += ev
        daystr += "</ul>"
        daystr += '</span>'
        daystr += '</td>'

        return daystr