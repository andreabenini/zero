#!/usr/bin/env bash
#
# Deploying a brand new standalone configuration to a virtual machine for debugging
#
HOST=192.168.122.151
USERNAME=arch

PACKAGE=../zero.tar.gz

# Stage 1 - wayland environment installation
stageInstall() {
    ssh $USERNAME@$HOST "sudo pacman -S --noconfirm labwc foot swaybg wlr-randr waybar fuzzel procps-ng python-pyaml"
}

# Stage Final - install the entire package and setup standalone mode
stageDeploy() {
    echo "Creating and copying $PACKAGE.."
    tar zcf $PACKAGE ./
    scp $PACKAGE $USERNAME@$HOST:.
    rm -f $PACKAGE

    echo "Installing zero"
    ssh $USERNAME@$HOST "rm -rf zero && mkdir zero && tar zxf zero.tar.gz -C ./zero/ && rm zero.tar.gz"
    ssh $USERNAME@$HOST "echo '~/zero/standalone.sh ~/zero/profiles/standalone-test/' > start.sh && chmod +x start.sh"
}

# Stage LoginManager - Install and use the login manager
stageLoginManager() {
    ssh $USERNAME@$HOST "sudo pacman -S --noconfirm make"
    ssh $USERNAME@$HOST "cd zero && sudo ./login/install.sh && sudo reboot"
    # ssh $USERNAME@$HOST ""
}


# What do you want to execute now ?
# stageInstall
# stageDeploy
stageLoginManager