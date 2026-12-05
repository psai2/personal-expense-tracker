from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class SignUpForm(UserCreationForm):

  class Meta:

    model = User
    fields = [ 'username', 'password1', 'password2' ]

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    self.fields['username'].widget.attrs.update({
      'placeholder' : 'Enter the Username',
      'class' : 'form-control',
    })

    self.fields['password1'].widget.attrs.update({
      'placeholder' : 'Create the Password',
      'class' : 'form-control',
    })
    self.fields['password2'].widget.attrs.update({
      'placeholder' : 'Confirm the Password',
      'class' : 'form-control',
    })

    