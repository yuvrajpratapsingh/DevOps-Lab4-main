FROM alpine:3.22
RUN apk add --no-cache git git-daemon
COPY evidence/gitops-remote.git /srv/git/lab4-gitops.git
EXPOSE 9418
ENTRYPOINT ["git", "daemon", "--reuseaddr", "--base-path=/srv/git", "--export-all", "--enable=receive-pack", "--verbose"]
