from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Course, Lesson, Question, Choice, Submission, Enrollment


class ExamTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.user = User.objects.create_user('student', password='local-test')
        cls.other = User.objects.create_user('other', password='local-test')
        cls.admin = User.objects.create_superuser('admin', password='local-test')
        cls.course = Course.objects.create(name='Django', description='Basics')
        cls.lesson = Lesson.objects.create(course=cls.course, title='Models', content='ORM lesson')
        cls.question = Question.objects.create(course=cls.course, lesson=cls.lesson, question_text='Which?', grade=2)
        cls.correct = Choice.objects.create(question=cls.question, choice_text='Row', is_correct=True)
        cls.wrong = Choice.objects.create(question=cls.question, choice_text='Column')
        cls.enrollment = Enrollment.objects.create(course=cls.course, user=cls.user)
        cls.other_course = Course.objects.create(name='Other', description='Other')
        cls.other_question = Question.objects.create(course=cls.other_course, question_text='Other?')
        cls.foreign = Choice.objects.create(question=cls.other_question, choice_text='Foreign', is_correct=True)

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse('onlinecourse:submit', args=[self.course.pk])

    def attempt(self, choices):
        return self.client.post(self.url, {'choice_exam': [c.pk for c in choices]})

    def test_detail(self):
        response = self.client.get(reverse('onlinecourse:course_details', args=[self.course.pk]))
        self.assertContains(response, 'ORM lesson')
        self.assertContains(response, 'Which?')
        self.assertTemplateUsed(response, 'onlinecourse/course_details_bootstrap.html')

    def test_pass(self):
        r = self.attempt([self.correct])
        self.assertEqual(r.status_code, 302)
        result = self.client.get(r.url)
        self.assertContains(result, 'Congratulations')
        self.assertEqual(result.context['grade'], 100)
        self.assertEqual(Submission.objects.get().enrollment, self.enrollment)

    def test_fail(self):
        r = self.attempt([self.wrong])
        self.assertEqual(self.client.get(r.url).context['grade'], 0)

    def test_blank(self):
        r = self.attempt([])
        self.assertEqual(self.client.get(r.url).context['grade'], 0)

    def test_foreign_choices_excluded(self):
        self.attempt([self.correct, self.foreign])
        self.assertEqual(list(Submission.objects.get().choices.all()), [self.correct])

    def test_multi_select(self):
        another = Choice.objects.create(question=self.question, choice_text='Also correct', is_correct=True)
        self.assertEqual(self.client.get(self.attempt([self.correct]).url).context['grade'], 0)
        self.assertEqual(self.client.get(self.attempt([self.correct, another]).url).context['grade'], 100)

    def test_private_results(self):
        r = self.attempt([self.correct])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(r.url).status_code, 404)

    def test_enrollment_required(self):
        self.client.force_login(self.other)
        self.assertEqual(self.attempt([self.correct]).status_code, 404)

    def test_post_and_login_required(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.client.logout()
        self.assertEqual(self.attempt([self.correct]).status_code, 302)
        self.assertEqual(Submission.objects.count(), 0)

    def test_admin(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse('admin:index'))
        for text in ['Authentication and Authorization','OnlineCourse','Questions','Choices','Submissions']:
            self.assertContains(r, text)
