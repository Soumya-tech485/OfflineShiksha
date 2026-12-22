#!/bin/bash
cd "$(dirname "$0")"
case "$1" in
  server) ./run.sh ;;
  ip) hostname -I | awk '{print $1}' ;;
  urls) IP=$(hostname -I | awk '{print $1}')
        echo "Teacher dashboard : http://$IP:8000/"
        echo "Teacher mobile app: http://$IP:8000/teacher-app/"
        echo "Student app (web) : http://$IP:8000/student"
        echo "Library + search  : http://$IP:8000/learn" ;;
  bundle) python3 scripts/make_bundle.py ;;
  *) echo "usage: ./product.sh [server|ip|urls|bundle]" ;;
esac
