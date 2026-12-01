#//@ python: 3.8
#//@ django: 4.2
password = User.objects.make_random_password(length=12)  #~ django-make-random-password
