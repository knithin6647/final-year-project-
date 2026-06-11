from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
			path("UserLogin.html", views.UserLogin, name="UserLogin"),
			path("UserLoginAction", views.UserLoginAction, name="UserLoginAction"),
			path("Signup.html", views.Signup, name="Signup"),
			path("SignupClicked", views.SignupClicked, name="SignupClicked"),	    
			path("ApplyLoan", views.ApplyLoan, name="ApplyLoan"),
			path("ApplyLoanAction", views.ApplyLoanAction, name="ApplyLoanAction"),	  
			path("Verification", views.Verification, name="Verification"),	
			path("verifyPayment", views.verifyPayment, name="verifyPayment"),
            path('', views.index, name='home'),
]