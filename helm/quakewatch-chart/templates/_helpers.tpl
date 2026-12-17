{{/* Base name for all resources: the release name (helm install <name> ...) */}}
{{- define "quakewatch.fullname" -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/* Labels that never change - used by selectors (immutable in a Deployment) */}}
{{- define "quakewatch.selectorLabels" -}}
app.kubernetes.io/name: quakewatch
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/* Common labels for every resource */}}
{{- define "quakewatch.labels" -}}
{{ include "quakewatch.selectorLabels" . }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
app.kubernetes.io/version: {{ .Values.image.tag | default .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/* Full image reference */}}
{{- define "quakewatch.image" -}}
{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}
{{- end }}

{{/* In-cluster URL of the health endpoint (Service DNS name) */}}
{{- define "quakewatch.healthUrl" -}}
http://{{ include "quakewatch.fullname" . }}.{{ .Release.Namespace }}.svc.cluster.local:{{ .Values.service.port }}/health
{{- end }}
