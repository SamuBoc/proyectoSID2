"""Formulario de creación de eventos con campos específicos por tipo."""

from django import forms

from .constants import EventType

_DT_INPUT = forms.DateTimeInput(
    attrs={"class": "form-control", "type": "datetime-local"},
    format="%Y-%m-%dT%H:%M",
)


def _split_lines(value):
    """Convierte texto multilínea/coma en lista limpia."""
    if not value:
        return []
    parts = []
    for chunk in value.replace(",", "\n").splitlines():
        chunk = chunk.strip()
        if chunk:
            parts.append(chunk)
    return parts


class EventCreateForm(forms.Form):
    # --- Comunes ---
    title = forms.CharField(label="Título", max_length=150,
                            widget=forms.TextInput(attrs={"class": "form-control"}))
    description = forms.CharField(label="Descripción",
                                  widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}))
    type = forms.ChoiceField(label="Tipo", choices=EventType.choices,
                             widget=forms.Select(attrs={"class": "form-select", "id": "event_type"}))
    start_datetime = forms.DateTimeField(label="Inicio", widget=_DT_INPUT,
                                         input_formats=["%Y-%m-%dT%H:%M"])
    end_datetime = forms.DateTimeField(label="Fin", widget=_DT_INPUT,
                                       input_formats=["%Y-%m-%dT%H:%M"])
    location = forms.CharField(label="Lugar", max_length=150,
                               widget=forms.TextInput(attrs={"class": "form-control"}))
    max_attendees = forms.IntegerField(label="Cupos", min_value=1,
                                       widget=forms.NumberInput(attrs={"class": "form-control"}))

    # --- Taller ---
    w_required_materials = forms.CharField(label="Materiales requeridos (uno por línea)",
                                           required=False,
                                           widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    w_prerequisite_subject_code = forms.CharField(label="Código materia prerequisito", required=False,
                                                  widget=forms.TextInput(attrs={"class": "form-control"}))
    w_prerequisite_subject_name = forms.CharField(label="Nombre materia prerequisito", required=False,
                                                  widget=forms.TextInput(attrs={"class": "form-control"}))
    w_minimum_semester = forms.IntegerField(label="Semestre mínimo", required=False,
                                            widget=forms.NumberInput(attrs={"class": "form-control"}))

    # --- Charla ---
    t_speaker_name = forms.CharField(label="Conferencista", required=False,
                                     widget=forms.TextInput(attrs={"class": "form-control"}))
    t_speaker_profile = forms.CharField(label="Perfil del conferencista", required=False,
                                        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    t_speaker_affiliation = forms.CharField(label="Afiliación", required=False,
                                            widget=forms.TextInput(attrs={"class": "form-control"}))
    t_related_links = forms.CharField(label="Enlaces (uno por línea)", required=False,
                                      widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    t_extended_description = forms.CharField(label="Descripción extendida", required=False,
                                             widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}))

    # --- Torneo ---
    to_sport = forms.CharField(label="Deporte", required=False,
                               widget=forms.TextInput(attrs={"class": "form-control"}))
    to_rules = forms.CharField(label="Reglas", required=False,
                               widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    to_number_of_teams = forms.IntegerField(label="Nº de equipos", required=False,
                                            widget=forms.NumberInput(attrs={"class": "form-control"}))
    to_players_per_team = forms.IntegerField(label="Jugadores por equipo", required=False,
                                             widget=forms.NumberInput(attrs={"class": "form-control"}))
    to_tournament_structure = forms.CharField(label="Estructura (eliminación, grupos…)", required=False,
                                              widget=forms.TextInput(attrs={"class": "form-control"}))

    # --- Voluntariado ---
    v_cause = forms.CharField(label="Causa / comunidad", required=False,
                              widget=forms.TextInput(attrs={"class": "form-control"}))
    v_required_hours = forms.IntegerField(label="Horas requeridas", required=False,
                                          widget=forms.NumberInput(attrs={"class": "form-control"}))
    v_activities = forms.CharField(label="Actividades (una por línea)", required=False,
                                   widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    v_meeting_point = forms.CharField(label="Punto de encuentro", required=False,
                                      widget=forms.TextInput(attrs={"class": "form-control"}))
    v_responsible = forms.CharField(label="Responsable", required=False,
                                    widget=forms.TextInput(attrs={"class": "form-control"}))

    # --- Otro ---
    o_notes = forms.CharField(label="Información adicional", required=False,
                              widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}))

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_datetime")
        end = cleaned.get("end_datetime")
        if start and end and end <= start:
            self.add_error("end_datetime", "La fecha de fin debe ser posterior al inicio.")
        return cleaned

    def build_event_data(self):
        """Arma el dict que consume events.services.create_event."""
        cd = self.cleaned_data
        data = {
            "title": cd["title"],
            "description": cd["description"],
            "type": cd["type"],
            "start_datetime": cd["start_datetime"],
            "end_datetime": cd["end_datetime"],
            "location": cd["location"],
            "max_attendees": cd["max_attendees"],
            "workshop_details": None,
            "talk_details": None,
            "tournament_details": None,
            "volunteering_details": None,
            "other_details": None,
        }
        etype = cd["type"]
        if etype == EventType.WORKSHOP:
            data["workshop_details"] = {
                "required_materials": _split_lines(cd.get("w_required_materials")),
                "prerequisite_subject_code": cd.get("w_prerequisite_subject_code") or None,
                "prerequisite_subject_name": cd.get("w_prerequisite_subject_name") or None,
                "minimum_semester": cd.get("w_minimum_semester"),
            }
        elif etype == EventType.TALK:
            data["talk_details"] = {
                "speaker_name": cd.get("t_speaker_name"),
                "speaker_profile": cd.get("t_speaker_profile"),
                "speaker_affiliation": cd.get("t_speaker_affiliation"),
                "related_links": _split_lines(cd.get("t_related_links")),
                "extended_description": cd.get("t_extended_description"),
            }
        elif etype == EventType.TOURNAMENT:
            data["tournament_details"] = {
                "sport": cd.get("to_sport"),
                "rules": cd.get("to_rules"),
                "number_of_teams": cd.get("to_number_of_teams"),
                "players_per_team": cd.get("to_players_per_team"),
                "tournament_structure": cd.get("to_tournament_structure"),
            }
        elif etype == EventType.VOLUNTEERING:
            data["volunteering_details"] = {
                "cause": cd.get("v_cause"),
                "required_hours": cd.get("v_required_hours"),
                "activities": _split_lines(cd.get("v_activities")),
                "meeting_point": cd.get("v_meeting_point"),
                "responsible": cd.get("v_responsible"),
            }
        else:
            data["other_details"] = {"notes": cd.get("o_notes")}
        return data
