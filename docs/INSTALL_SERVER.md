# Install the hub server

## Laptop (fastest)
1. `./deploy/install_server.sh`
2. `./product.sh server`
3. `./product.sh urls` and share the student/teacher links.

## Docker
    docker build -t offlineshiksha -f deploy/Dockerfile .
    docker run -p 8000:8000 -v $(pwd)/server/data:/app/server/data offlineshiksha

## Linux service (always-on)
    sudo cp deploy/offlineshiksha.service /etc/systemd/system/
    sudo systemctl enable --now offlineshiksha

Change the teacher PIN in `server/hub_pin.txt`.
