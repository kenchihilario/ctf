#!/bin/sh
: "${FLAG:?Set the FLAG environment variable}"
printf '%s\n' "$FLAG" > /home/ctf/flag.txt
exec socat TCP-LISTEN:1337,reuseaddr,fork EXEC:/home/ctf/vuln,stderr
