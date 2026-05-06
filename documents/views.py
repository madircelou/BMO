from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, Http404
from django.contrib import messages
from django.shortcuts import redirect
from demandes.models import Demande
from .generators import generate_word_fiche, generate_pdf_fiche


@login_required
def download_word(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not (user.is_superuser or user.role in ['ADMIN', 'DIRECTION', 'RH'] or demande.manager == user):
        messages.error(request, 'Accès non autorisé.')
        return redirect('demandes:detail', pk=pk)

    try:
        doc_bytes = generate_word_fiche(demande)
        response = HttpResponse(
            doc_bytes,
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = f'attachment; filename="Fiche_{demande.reference}.docx"'
        return response
    except Exception as e:
        messages.error(request, f'Erreur lors de la génération du document Word: {e}')
        return redirect('demandes:detail', pk=pk)


@login_required
def download_pdf(request, pk):
    demande = get_object_or_404(Demande, pk=pk)
    user = request.user
    if not (user.is_superuser or user.role in ['ADMIN', 'DIRECTION', 'RH'] or demande.manager == user):
        messages.error(request, 'Accès non autorisé.')
        return redirect('demandes:detail', pk=pk)

    try:
        pdf_bytes = generate_pdf_fiche(demande)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Fiche_{demande.reference}.pdf"'
        return response
    except Exception as e:
        messages.error(request, f'Erreur lors de la génération du PDF: {e}')
        return redirect('demandes:detail', pk=pk)
