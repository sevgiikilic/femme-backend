from django.core.mail import send_mail
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import User, EmailPIN
from .serializers import RequestPINSerializer, VerifyPINSerializer, UserSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def request_pin(request):
    """Email gönder: 6 haneli PIN kodu."""
    s = RequestPINSerializer(data=request.data)
    if not s.is_valid():
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    email = s.validated_data['email'].lower()
    pin_obj = EmailPIN.generate(email)

    subject = 'femme — giriş kodun'
    body = (
        f'Merhaba,\n\n'
        f'femme uygulamasına giriş için kodun:\n\n'
        f'  {pin_obj.pin}\n\n'
        f'Bu kod {settings.PIN_EXPIRY_MINUTES} dakika geçerlidir.\n'
        f'Eğer giriş yapmaya çalışmadıysan bu emaili yoksay.\n\n'
        f'— femme'
    )

    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
    except Exception as e:
        return Response(
            {'detail': f'Email gönderilemedi: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response({'detail': 'PIN gönderildi.'})


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_pin(request):
    """PIN doğrula → JWT token döndür, kullanıcıyı oluştur/getir."""
    s = VerifyPINSerializer(data=request.data)
    if not s.is_valid():
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    email = s.validated_data['email'].lower()
    pin = s.validated_data['pin']

    pin_obj = (
        EmailPIN.objects
        .filter(email=email, is_used=False)
        .order_by('-created_at')
        .first()
    )

    if not pin_obj or pin_obj.pin != pin or not pin_obj.is_valid():
        return Response(
            {'detail': 'Geçersiz veya süresi dolmuş kod.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    pin_obj.is_used = True
    pin_obj.save()

    user, _ = User.objects.get_or_create(email=email)

    refresh = RefreshToken.for_user(user)
    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserSerializer(user).data,
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """Refresh token ile yeni access token al."""
    token = request.data.get('refresh')
    if not token:
        return Response({'detail': 'refresh token gerekli.'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        refresh = RefreshToken(token)
        return Response({'access': str(refresh.access_token), 'refresh': str(refresh)})
    except TokenError as e:
        return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """Refresh token'ı blacklist'e ekle."""
    token = request.data.get('refresh')
    if token:
        try:
            RefreshToken(token).blacklist()
        except TokenError:
            pass
    return Response({'detail': 'Çıkış yapıldı.'})


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def me(request):
    """Giriş yapmış kullanıcının bilgileri / güncelleme."""
    if request.method == 'GET':
        return Response(UserSerializer(request.user).data)

    s = UserSerializer(request.user, data=request.data, partial=True)
    if s.is_valid():
        s.save()
        return Response(s.data)
    return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)
