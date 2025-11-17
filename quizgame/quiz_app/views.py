from django.shortcuts import render, redirect
from .models import Quiz, Question, Option, QuizAttempt
from django.contrib.auth.decorators import login_required

def home(request):
    quizzes = Quiz.objects.all()
    return render(request, "quiz_app/home.html", {"quizzes": quizzes})

@login_required
@login_required

def take_quiz(request, quiz_id):
    quiz = Quiz.objects.get(id=quiz_id)
    questions = list(Question.objects.filter(quiz=quiz).order_by('id'))

    total = len(questions)

    # Initialize quiz on first visit
    if 'q_index' not in request.session:
        request.session['q_index'] = 0
        request.session['score'] = 0

    index = request.session['q_index']

    if request.method == "POST":
        selected = request.POST.get("option", None)
        if selected:
            option = Option.objects.get(id=selected)
            if option.is_correct:
                request.session['score'] += 1

        # Move to next question
        request.session['q_index'] += 1
        index = request.session['q_index']

        # If quiz finished
        if index >= total:
            score = request.session['score']
            request.session.pop('q_index', None)
            request.session.pop('score', None)
            QuizAttempt.objects.create(user=request.user, quiz=quiz, score=score)
            return redirect("quiz_result", quiz_id=quiz.id, score=score)

    # Display current question
    question = questions[index]
    options = question.option_set.all()

    return render(request, "quiz_app/quiz_question.html", {
        "quiz": quiz,
        "question": question,
        "options": options,
        "index": index + 1,
        "total": total,
    })


@login_required
def quiz_result(request, quiz_id, score):
    quiz = Quiz.objects.get(id=quiz_id)
    questions = Question.objects.filter(quiz=quiz)
    return render(request, "quiz_app/quiz_result.html",
                  {"quiz": quiz, "questions": questions, "score": score})
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Max

def leaderboard(request, quiz_id):
    quiz = Quiz.objects.get(id=quiz_id)

    # Get highest score per user for this quiz
    rankings = QuizAttempt.objects.filter(quiz=quiz) \
        .values('user__username') \
        .annotate(best_score=Max('score')) \
        .order_by('-best_score')

    return render(request, "quiz_app/leaderboard.html", {
        "quiz": quiz,
        "rankings": rankings
    })


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        else:
            return render(request, "quiz_app/login.html", {"error": "Invalid Credentials"})
    return render(request, "quiz_app/login.html")

def user_signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        User.objects.create_user(username=username, password=password)
        return redirect("login")
    return render(request, "quiz_app/signup.html")

def user_logout(request):
    logout(request)
    return redirect("login")
