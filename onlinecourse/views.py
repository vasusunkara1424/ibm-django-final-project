from django.shortcuts import render
from django.http import HttpResponseRedirect
# <HINT> Import any new Models here
from .models import Course, Enrollment, Question, Choice, Submission
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import F
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views import generic
from django.contrib.auth import login, logout, authenticate
import logging
# Get an instance of a logger
logger = logging.getLogger(__name__)
# Create your views here.


def registration_request(request):
    context = {}
    if request.method == 'GET':
        return render(request, 'onlinecourse/user_registration_bootstrap.html', context)
    elif request.method == 'POST':
        # Check if user exists
        username = request.POST['username']
        password = request.POST['psw']
        first_name = request.POST['firstname']
        last_name = request.POST['lastname']
        user_exist = False
        try:
            User.objects.get(username=username)
            user_exist = True
        except:
            logger.error("New user")
        if not user_exist:
            user = User.objects.create_user(username=username, first_name=first_name, last_name=last_name,
                                            password=password)
            login(request, user)
            return redirect("onlinecourse:index")
        else:
            context['message'] = "User already exists."
            return render(request, 'onlinecourse/user_registration_bootstrap.html', context)


def login_request(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['psw']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('onlinecourse:index')
        else:
            context['message'] = "Invalid username or password."
            return render(request, 'onlinecourse/user_login_bootstrap.html', context)
    else:
        return render(request, 'onlinecourse/user_login_bootstrap.html', context)


def logout_request(request):
    logout(request)
    return redirect('onlinecourse:index')


def check_if_enrolled(user, course):
    is_enrolled = False
    if user.id is not None:
        # Check if user enrolled
        num_results = Enrollment.objects.filter(user=user, course=course).count()
        if num_results > 0:
            is_enrolled = True
    return is_enrolled


# CourseListView
class CourseListView(generic.ListView):
    template_name = 'onlinecourse/course_list_bootstrap.html'
    context_object_name = 'course_list'

    def get_queryset(self):
        user = self.request.user
        courses = Course.objects.order_by('-total_enrollment')[:10]
        for course in courses:
            if user.is_authenticated:
                course.is_enrolled = check_if_enrolled(user, course)
        return courses


class CourseDetailView(generic.DetailView):
    model = Course
    template_name = 'onlinecourse/course_details_bootstrap.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_enrolled'] = check_if_enrolled(self.request.user, self.object)
        context['questions'] = self.object.question_set.prefetch_related('choice_set')
        context['lessons'] = self.object.lesson_set.order_by('order', 'pk')
        return context


@login_required(login_url="onlinecourse:login")
@require_POST
@transaction.atomic
def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    is_enrolled = check_if_enrolled(user, course)
    if not is_enrolled and user.is_authenticated:
        # Create an enrollment
        Enrollment.objects.create(user=user, course=course, mode='honor')
        Course.objects.filter(pk=course.pk).update(total_enrollment=F("total_enrollment") + 1)

    return HttpResponseRedirect(reverse(viewname='onlinecourse:course_details', args=(course.id,)))



def extract_answers(request):
    """Extract valid integer choice identifiers from the exam form."""
    selected = set()
    for key in request.POST:
        if key.startswith('choice'):
            for value in request.POST.getlist(key):
                try:
                    selected.add(int(value))
                except (TypeError, ValueError):
                    continue
    return selected


@login_required(login_url='onlinecourse:login')
@require_POST
@transaction.atomic
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    selected_ids = extract_answers(request)
    selected = Choice.objects.filter(question__course=course, pk__in=selected_ids)
    submission.choices.set(selected)
    return redirect('onlinecourse:show_exam_result', course_id=course.pk,
                    submission_id=submission.pk)


@login_required(login_url='onlinecourse:login')
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(
        Submission, pk=submission_id, enrollment__user=request.user,
        enrollment__course=course)
    selected_ids = set(submission.choices.values_list('id', flat=True))
    score, total = 0, 0
    results = []
    for question in course.question_set.prefetch_related('choice_set'):
        choices = list(question.choice_set.all())
        correct = {choice.pk for choice in choices if choice.is_correct}
        selected = {choice.pk for choice in choices if choice.pk in selected_ids}
        passed_question = bool(correct) and correct == selected
        points = question.grade if passed_question else 0
        score += points
        total += question.grade
        results.append({'question': question, 'is_correct': passed_question, 'points': points,
                        'choices': [{'text': c.choice_text, 'selected': c.pk in selected,
                                     'correct': c.is_correct} for c in choices]})
    grade = round(100 * score / total, 2) if total else 0
    return render(request, 'onlinecourse/exam_result_bootstrap.html',
                  {'course': course, 'submission': submission, 'grade': grade,
                   'score': score, 'total': total, 'results': results})
