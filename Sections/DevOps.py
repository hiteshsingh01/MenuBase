import streamlit as st
import subprocess
import json
import requests
import yaml
import os
from datetime import datetime
import paramiko
from typing import Tuple
import xml.etree.ElementTree as ET
import base64

def log_command(command):
    """Log command to file"""
    with open("command_log.txt", "a") as f:
        f.write(f"{datetime.now()}: {command}\n")

def run_command(command, shell=True):
    """Run shell command and return result"""
    try:
        result = subprocess.run(command, shell=shell, capture_output=True, text=True, timeout=30)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def run_ssh_command(command: str, client: paramiko.SSHClient) -> Tuple[str, str]:
    try:
        stdin, stdout, stderr = client.exec_command(command)
        output = stdout.read().decode()
        error = stderr.read().decode()
        return output, error
    except Exception as e:
        return '', str(e)

def devops_section(sub_choice=None):
    st.markdown('<h1 class="section-header">DevOps Automation Platform</h1>', unsafe_allow_html=True)
    
    if sub_choice == "Docker":
        docker_section()
    elif sub_choice == "Local Docker":
        local_docker_section()
    elif sub_choice == "Jenkins":
        jenkins_section()
    elif sub_choice == "Kubernetes":
        kubernetes_section()
    else:
        st.info("Please select a DevOps tool from the sidebar.")

def docker_section():
    st.subheader("Docker SSH Automation Platform")
    st.markdown("---")
    st.subheader("SSH Connection Required")

    with st.sidebar.expander("SSH Connection Setup (for Docker)", expanded=True):
        host = st.text_input("Hostname / IP", placeholder="e.g. 192.168.1.10", key="docker_ssh_host")
        port = st.number_input("Port", min_value=1, max_value=65535, value=22, key="docker_ssh_port")
        username = st.text_input("Username", placeholder="e.g. root or ubuntu", key="docker_ssh_user")
        password = st.text_input("Password", type="password", key="docker_ssh_pass")

        if "docker_ssh_client" not in st.session_state:
            st.session_state.docker_ssh_client = None
        if "docker_ssh_connected" not in st.session_state:
            st.session_state.docker_ssh_connected = False

        if st.button("Connect via SSH (Docker)"):
            try:
                client = paramiko.SSHClient()
                client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                client.connect(hostname=host, port=int(port), username=username, password=password, timeout=10)
                st.session_state.docker_ssh_client = client
                st.session_state.docker_ssh_connected = True
                st.success("SSH Connection Established Successfully!")
            except Exception as e:
                st.session_state.docker_ssh_connected = False
                st.session_state.docker_ssh_client = None
                st.error(f"Connection Failed: {e}")

    if not st.session_state.docker_ssh_connected or st.session_state.docker_ssh_client is None:
        st.info("Please connect via SSH to automate Docker tasks.")
        return

    st.success("SSH Connected! You can now automate Docker tasks.")
    client = st.session_state.docker_ssh_client

    tab_names = [
        "Images", "Containers", "Networks", "Volumes", "Compose", "System", "Advanced", "Prompt"
    ]
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(tab_names)

    # --- Images ---
    with tab1:
        st.subheader("Docker Images Management")
        
        # Image listing and inspection
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List All Images"):
                output, error = run_ssh_command("docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}\t{{.CreatedAt}}'", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("List Dangling Images"):
                output, error = run_ssh_command("docker images -f 'dangling=true'", client)
                st.code(output) if not error else st.error(error)
        
        # Image operations
        st.markdown("---")
        st.subheader("Image Operations")
        
        # Pull images
        pull_image = st.text_input("Image to Pull (e.g. nginx:latest)", key="pull_img")
        if st.button("Pull Image") and pull_image:
            with st.spinner(f"Pulling {pull_image}..."):
                output, error = run_ssh_command(f"docker pull {pull_image}", client)
                st.success(f"Pulled {pull_image}") if not error else st.error(error)
        
        # Build images
        st.markdown("---")
        st.subheader("Build Images")
        build_name = st.text_input("Image Name (e.g. myapp:latest)", key="img_build")
        dockerfile = st.text_input("Dockerfile Path", value="./Dockerfile", key="img_build_dockerfile")
        build_context = st.text_input("Build Context", value=".", key="build_context")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Build Image") and build_name and dockerfile:
                with st.spinner(f"Building {build_name}..."):
                    output, error = run_ssh_command(f"docker build -t {build_name} -f {dockerfile} {build_context}", client)
                st.success(f"Built image {build_name}") if not error else st.error(error)
        
        with col2:
            if st.button("Build with No Cache"):
                with st.spinner(f"Building {build_name} without cache..."):
                    output, error = run_ssh_command(f"docker build --no-cache -t {build_name} -f {dockerfile} {build_context}", client)
                    st.success(f"Built image {build_name} without cache") if not error else st.error(error)
        
        # Image inspection
        st.markdown("---")
        st.subheader("Image Inspection")
        inspect_image = st.text_input("Image to Inspect", key="inspect_img")
        if st.button("Inspect Image") and inspect_image:
            output, error = run_ssh_command(f"docker inspect {inspect_image}", client)
            st.json(output) if not error else st.error(error)
        
        # Image history
        if st.button("Show Image History") and inspect_image:
            output, error = run_ssh_command(f"docker history {inspect_image}", client)
            st.code(output) if not error else st.error(error)
        
        # Image operations
        st.markdown("---")
        st.subheader("Image Management")
        
        # Remove images
        image_name = st.text_input("Image Name to Remove", key="img_rm")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Remove Image") and image_name:
                output, error = run_ssh_command(f"docker rmi {image_name}", client)
                st.success(f"Removed image {image_name}") if not error else st.error(error)
        
        with col2:
            if st.button("Force Remove Image") and image_name:
                output, error = run_ssh_command(f"docker rmi -f {image_name}", client)
                st.success(f"Force removed image {image_name}") if not error else st.error(error)
        
        # Tag images
        st.markdown("---")
        st.subheader("Image Tagging")
        source_image = st.text_input("Source Image", key="source_img")
        target_image = st.text_input("Target Image (e.g. myapp:v2)", key="target_img")
        if st.button("Tag Image") and source_image and target_image:
            output, error = run_ssh_command(f"docker tag {source_image} {target_image}", client)
            st.success(f"Tagged {source_image} as {target_image}") if not error else st.error(error)
        
        # Save and load images
        st.markdown("---")
        st.subheader("Image Export/Import")
        save_image = st.text_input("Image to Save", key="save_img")
        save_file = st.text_input("Save as (e.g. image.tar)", key="save_file")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save Image") and save_image and save_file:
                output, error = run_ssh_command(f"docker save {save_image} -o {save_file}", client)
                st.success(f"Saved {save_image} to {save_file}") if not error else st.error(error)
        
        with col2:
            load_file = st.text_input("File to Load", key="load_file")
            if st.button("Load Image") and load_file:
                output, error = run_ssh_command(f"docker load -i {load_file}", client)
                st.success(f"Loaded image from {load_file}") if not error else st.error(error)
        
        # Cleanup
        st.markdown("---")
        st.subheader("Image Cleanup")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Prune Unused Images"):
                output, error = run_ssh_command("docker image prune -f", client)
                st.success("Pruned unused images.") if not error else st.error(error)
        
        with col2:
            if st.button("Prune All Images"):
                output, error = run_ssh_command("docker image prune -a -f", client)
                st.success("Pruned all unused images.") if not error else st.error(error)
        
        with col3:
            if st.button("Remove Dangling Images"):
                output, error = run_ssh_command("docker image prune -f", client)
                st.success("Removed dangling images.") if not error else st.error(error)

    # --- Containers ---
    with tab2:
        st.subheader("Docker Containers Management")
        
        # Container listing
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("List All Containers"):
                output, error = run_ssh_command("docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}\t{{.Size}}'", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("List Running Containers"):
                output, error = run_ssh_command("docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'", client)
                st.code(output) if not error else st.error(error)
        
        with col3:
            if st.button("List Stopped Containers"):
                output, error = run_ssh_command("docker ps -f 'status=exited' --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'", client)
                st.code(output) if not error else st.error(error)
        
        # Container creation
        st.markdown("---")
        st.subheader("Create Containers")
        
        col1, col2 = st.columns(2)
        with col1:
            run_img = st.text_input("Image to Run", key="ctr_run_img")
            run_name = st.text_input("Container Name", key="ctr_run_name")
            run_ports = st.text_input("Port Mapping (host:container)", value="8080:80", key="ctr_run_ports")
            run_volumes = st.text_input("Volume Mapping (host:container)", key="ctr_volumes")
            run_env = st.text_input("Environment Variables (KEY=value,KEY2=value2)", key="ctr_env")
        
        with col2:
            run_network = st.text_input("Network Name", key="ctr_network")
            run_restart = st.selectbox("Restart Policy", ["no", "always", "unless-stopped", "on-failure"], key="ctr_restart")
            run_detached = st.checkbox("Run in Background", value=True, key="ctr_detached")
            run_command = st.text_input("Custom Command", key="ctr_command")
        
        if st.button("Run Container") and run_img and run_name:
            cmd = f"docker run"
            if run_detached:
                cmd += " -d"
            cmd += f" --name {run_name}"
            if run_ports:
                cmd += f" -p {run_ports}"
            if run_volumes:
                cmd += f" -v {run_volumes}"
            if run_env:
                env_vars = run_env.split(',')
                for env_var in env_vars:
                    cmd += f" -e {env_var.strip()}"
            if run_network:
                cmd += f" --network {run_network}"
            cmd += f" --restart={run_restart}"
            cmd += f" {run_img}"
            if run_command:
                cmd += f" {run_command}"
            
            with st.spinner(f"Starting container {run_name}..."):
                output, error = run_ssh_command(cmd, client)
            st.success(f"Started container {run_name}") if not error else st.error(error)
        
        # Container operations
        st.markdown("---")
        st.subheader("Container Operations")
        
        ctr_id = st.text_input("Container ID/Name for Action", key="ctr_id")
        
        if ctr_id:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("Start Container"):
                    output, error = run_ssh_command(f"docker start {ctr_id}", client)
                    st.success(f"Started {ctr_id}") if not error else st.error(error)
            
            with col2:
                if st.button("Stop Container"):
                    output, error = run_ssh_command(f"docker stop {ctr_id}", client)
                    st.success(f"Stopped {ctr_id}") if not error else st.error(error)
            
            with col3:
                if st.button("Restart Container"):
                    output, error = run_ssh_command(f"docker restart {ctr_id}", client)
                    st.success(f"Restarted {ctr_id}") if not error else st.error(error)
            
            with col4:
                if st.button("Pause Container"):
                    output, error = run_ssh_command(f"docker pause {ctr_id}", client)
                    st.success(f"Paused {ctr_id}") if not error else st.error(error)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("Unpause Container"):
                    output, error = run_ssh_command(f"docker unpause {ctr_id}", client)
                    st.success(f"Unpaused {ctr_id}") if not error else st.error(error)
            
            with col2:
                if st.button("Remove Container"):
                    output, error = run_ssh_command(f"docker rm {ctr_id}", client)
                    st.success(f"Removed {ctr_id}") if not error else st.error(error)
            
            with col3:
                if st.button("Force Remove Container"):
                    output, error = run_ssh_command(f"docker rm -f {ctr_id}", client)
                    st.success(f"Force removed {ctr_id}") if not error else st.error(error)
            
            with col4:
                if st.button("Kill Container"):
                    output, error = run_ssh_command(f"docker kill {ctr_id}", client)
                    st.success(f"Killed {ctr_id}") if not error else st.error(error)
        
        # Container inspection and logs
        st.markdown("---")
        st.subheader("Container Inspection")
        
        if ctr_id:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Inspect Container"):
                    output, error = run_ssh_command(f"docker inspect {ctr_id}", client)
                    st.json(output) if not error else st.error(error)
            
            with col2:
                if st.button("Show Container Logs"):
                    output, error = run_ssh_command(f"docker logs {ctr_id}", client)
                    st.code(output) if not error else st.error(error)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Show Container Stats"):
                    output, error = run_ssh_command(f"docker stats {ctr_id} --no-stream", client)
                    st.code(output) if not error else st.error(error)
            
            with col2:
                if st.button("Show Container Processes"):
                    output, error = run_ssh_command(f"docker top {ctr_id}", client)
                    st.code(output) if not error else st.error(error)
        
        # Container execution
        st.markdown("---")
        st.subheader("Container Execution")
        
        if ctr_id:
            exec_command = st.text_input("Command to Execute", value="/bin/bash", key="exec_cmd")
            if st.button("Execute Command"):
                output, error = run_ssh_command(f"docker exec -it {ctr_id} {exec_command}", client)
                st.code(output) if not error else st.error(error)
        
        # Container commit and export
        st.markdown("---")
        st.subheader("Container Export")
        
        if ctr_id:
            commit_name = st.text_input("New Image Name (e.g. myapp:v1)", key="commit_name")
            if st.button("Commit Container"):
                output, error = run_ssh_command(f"docker commit {ctr_id} {commit_name}", client)
                st.success(f"Committed {ctr_id} as {commit_name}") if not error else st.error(error)
            
            export_file = st.text_input("Export as (e.g. container.tar)", key="export_file")
            if st.button("Export Container"):
                output, error = run_ssh_command(f"docker export {ctr_id} -o {export_file}", client)
                st.success(f"Exported {ctr_id} to {export_file}") if not error else st.error(error)
        
        # Container cleanup
        st.markdown("---")
        st.subheader("Container Cleanup")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Prune Stopped Containers"):
                output, error = run_ssh_command("docker container prune -f", client)
                st.success("Pruned stopped containers.") if not error else st.error(error)
        
        with col2:
            if st.button("Stop All Containers"):
                output, error = run_ssh_command("docker stop $(docker ps -q)", client)
                st.success("Stopped all containers.") if not error else st.error(error)
        
        with col3:
            if st.button("Remove All Stopped Containers"):
                output, error = run_ssh_command("docker container prune -f", client)
                st.success("Removed all stopped containers.") if not error else st.error(error)

    # --- Networks ---
    with tab3:
        st.subheader("Docker Networks Management")
        
        # Network listing
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List All Networks"):
                output, error = run_ssh_command("docker network ls --format 'table {{.Name}}\t{{.ID}}\t{{.Driver}}\t{{.Scope}}'", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Show Network Details"):
                output, error = run_ssh_command("docker network ls", client)
                st.code(output) if not error else st.error(error)
        
        # Network creation
        st.markdown("---")
        st.subheader("Create Networks")
        
        col1, col2 = st.columns(2)
        with col1:
            net_name = st.text_input("Network Name", key="net_create")
            net_driver = st.selectbox("Network Driver", ["bridge", "host", "overlay", "macvlan", "none"], key="net_driver")
        
        with col2:
            net_subnet = st.text_input("Subnet (e.g. 172.20.0.0/16)", key="net_subnet")
            net_gateway = st.text_input("Gateway (e.g. 172.20.0.1)", key="net_gateway")
        
        if st.button("Create Network") and net_name:
            cmd = f"docker network create"
            if net_driver != "bridge":
                cmd += f" --driver {net_driver}"
            if net_subnet:
                cmd += f" --subnet {net_subnet}"
            if net_gateway:
                cmd += f" --gateway {net_gateway}"
            cmd += f" {net_name}"
            
            output, error = run_ssh_command(cmd, client)
            st.success(f"Created network {net_name}") if not error else st.error(error)
        
        # Network operations
        st.markdown("---")
        st.subheader("Network Operations")
        
        net_id = st.text_input("Network Name/ID for Action", key="net_id")
        
        if net_id:
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Inspect Network"):
                    output, error = run_ssh_command(f"docker network inspect {net_id}", client)
                    st.json(output) if not error else st.error(error)
            
            with col2:
                if st.button("Remove Network"):
                    output, error = run_ssh_command(f"docker network rm {net_id}", client)
                    st.success(f"Removed network {net_id}") if not error else st.error(error)
            
            with col3:
                if st.button("Connect Container"):
                    container_name = st.text_input("Container Name", key="connect_container")
                    if st.button("Connect") and container_name:
                        output, error = run_ssh_command(f"docker network connect {net_id} {container_name}", client)
                        st.success(f"Connected {container_name} to {net_id}") if not error else st.error(error)
        
        # Network cleanup
        st.markdown("---")
        st.subheader("Network Cleanup")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Prune Unused Networks"):
                output, error = run_ssh_command("docker network prune -f", client)
                st.success("Pruned unused networks.") if not error else st.error(error)
        
        with col2:
            if st.button("Remove All Unused Networks"):
                output, error = run_ssh_command("docker network prune -f", client)
                st.success("Removed all unused networks.") if not error else st.error(error)

    # --- Volumes ---
    with tab4:
        st.subheader("Docker Volumes Management")
        
        # Volume listing
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List All Volumes"):
                output, error = run_ssh_command("docker volume ls --format 'table {{.Name}}\t{{.Driver}}\t{{.Mountpoint}}'", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Show Volume Details"):
                output, error = run_ssh_command("docker volume ls", client)
                st.code(output) if not error else st.error(error)
        
        # Volume creation
        st.markdown("---")
        st.subheader("Create Volumes")
        
        col1, col2 = st.columns(2)
        with col1:
            vol_name = st.text_input("Volume Name", key="vol_create")
            vol_driver = st.selectbox("Volume Driver", ["local", "nfs", "cifs"], key="vol_driver")
        
        with col2:
            vol_label = st.text_input("Label (key=value)", key="vol_label")
            vol_opt = st.text_input("Driver Options (key=value)", key="vol_opt")
        
        if st.button("Create Volume") and vol_name:
            cmd = f"docker volume create"
            if vol_driver != "local":
                cmd += f" --driver {vol_driver}"
            if vol_label:
                cmd += f" --label {vol_label}"
            if vol_opt:
                cmd += f" --opt {vol_opt}"
            cmd += f" {vol_name}"
            
            output, error = run_ssh_command(cmd, client)
            st.success(f"Created volume {vol_name}") if not error else st.error(error)
        
        # Volume operations
        st.markdown("---")
        st.subheader("Volume Operations")
        
        vol_id = st.text_input("Volume Name for Action", key="vol_id")
        
        if vol_id:
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Inspect Volume"):
                    output, error = run_ssh_command(f"docker volume inspect {vol_id}", client)
                    st.json(output) if not error else st.error(error)
            
            with col2:
                if st.button("Remove Volume"):
                    output, error = run_ssh_command(f"docker volume rm {vol_id}", client)
                    st.success(f"Removed volume {vol_id}") if not error else st.error(error)
            
            with col3:
                if st.button("Backup Volume"):
                    backup_file = st.text_input("Backup File Name", value=f"{vol_id}_backup.tar", key="backup_file")
                    if st.button("Create Backup"):
                        output, error = run_ssh_command(f"docker run --rm -v {vol_id}:/data -v $(pwd):/backup alpine tar czf /backup/{backup_file} -C /data .", client)
                        st.success(f"Backed up {vol_id} to {backup_file}") if not error else st.error(error)
        
        # Volume cleanup
        st.markdown("---")
        st.subheader("Volume Cleanup")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Prune Unused Volumes"):
                output, error = run_ssh_command("docker volume prune -f", client)
                st.success("Pruned unused volumes.") if not error else st.error(error)
        
        with col2:
            if st.button("Remove All Unused Volumes"):
                output, error = run_ssh_command("docker volume prune -f", client)
                st.success("Removed all unused volumes.") if not error else st.error(error)

    # --- Compose ---
    with tab5:
        st.subheader("Docker Compose Management")
        
        # Compose file setup
        compose_file = st.text_input("Compose File Path (e.g. docker-compose.yml)", key="compose_file")
        
        if compose_file:
            # Compose operations
            st.markdown("---")
            st.subheader("Compose Operations")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Up (Start Services)"):
                    with st.spinner("Starting services..."):
                        output, error = run_ssh_command(f"docker compose -f {compose_file} up -d", client)
                        st.success("Compose up executed.") if not error else st.error(error)
                
                if st.button("Up with Build"):
                    with st.spinner("Building and starting services..."):
                        output, error = run_ssh_command(f"docker compose -f {compose_file} up -d --build", client)
                        st.success("Compose up with build executed.") if not error else st.error(error)
                
                if st.button("Down (Stop Services)"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} down", client)
                    st.success("Compose down executed.") if not error else st.error(error)
                
                if st.button("Down with Volumes"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} down -v", client)
                    st.success("Compose down with volumes executed.") if not error else st.error(error)
            
            with col2:
                if st.button("Restart Services"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} restart", client)
                    st.success("Services restarted.") if not error else st.error(error)
                
                if st.button("Stop Services"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} stop", client)
                    st.success("Services stopped.") if not error else st.error(error)
                
                if st.button("Start Services"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} start", client)
                    st.success("Services started.") if not error else st.error(error)
                
                if st.button("Scale Services"):
                    service_name = st.text_input("Service Name", key="scale_service")
                    replicas = st.number_input("Number of Replicas", min_value=1, value=1, key="scale_replicas")
                    if st.button("Scale"):
                        output, error = run_ssh_command(f"docker compose -f {compose_file} up -d --scale {service_name}={replicas}", client)
                        st.success(f"Scaled {service_name} to {replicas} replicas.") if not error else st.error(error)
            
            # Compose information
            st.markdown("---")
            st.subheader("Compose Information")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("List Compose Services"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} ps", client)
                    st.code(output) if not error else st.error(error)
            
            with col2:
                if st.button("Show Service Logs"):
                    service_name = st.text_input("Service Name for Logs", key="logs_service")
                    if st.button("Get Logs") and service_name:
                        output, error = run_ssh_command(f"docker compose -f {compose_file} logs {service_name}", client)
                        st.code(output) if not error else st.error(error)
            
            with col3:
                if st.button("Show All Logs"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} logs", client)
                    st.code(output) if not error else st.error(error)
            
            # Compose configuration
            st.markdown("---")
            st.subheader("Compose Configuration")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Validate Compose File"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} config", client)
                    st.code(output) if not error else st.error(error)
            
            with col2:
                if st.button("Show Compose Images"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} images", client)
                    st.code(output) if not error else st.error(error)
            
            # Compose cleanup
            st.markdown("---")
            st.subheader("Compose Cleanup")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Remove Services"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} rm -f", client)
                    st.success("Services removed.") if not error else st.error(error)
            
            with col2:
                if st.button("Remove with Volumes"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} rm -f -v", client)
                    st.success("Services and volumes removed.") if not error else st.error(error)
            
            with col3:
                if st.button("Prune Compose"):
                    output, error = run_ssh_command(f"docker compose -f {compose_file} down --remove-orphans", client)
                    st.success("Compose pruned.") if not error else st.error(error)
        else:
            st.info("Please enter a compose file path to manage Docker Compose services.")

    # --- System ---
    with tab6:
        st.subheader("Docker System Management")
        
        # System information
        st.markdown("---")
        st.subheader("System Information")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("System Info"):
                output, error = run_ssh_command("docker system info", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Docker Version"):
                output, error = run_ssh_command("docker version", client)
                st.code(output) if not error else st.error(error)
        
        # System monitoring
        st.markdown("---")
        st.subheader("System Monitoring")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("System Disk Usage"):
                output, error = run_ssh_command("docker system df", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("System Events"):
                output, error = run_ssh_command("docker system events --since 1h", client)
                st.code(output) if not error else st.error(error)
        
        with col3:
            if st.button("System Stats"):
                output, error = run_ssh_command("docker stats --no-stream", client)
                st.code(output) if not error else st.error(error)
        
        # System cleanup
        st.markdown("---")
        st.subheader("System Cleanup")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("System Prune"):
                output, error = run_ssh_command("docker system prune -f", client)
                st.success("System pruned.") if not error else st.error(error)

        with col2:
            if st.button("Prune All"):
                output, error = run_ssh_command("docker system prune -a -f", client)
                st.success("All unused resources pruned.") if not error else st.error(error)
        
        with col3:
            if st.button("Prune with Volumes"):
                output, error = run_ssh_command("docker system prune -a -f --volumes", client)
                st.success("All unused resources including volumes pruned.") if not error else st.error(error)
        
        # Docker daemon
        st.markdown("---")
        st.subheader("Docker Daemon")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Daemon Info"):
                output, error = run_ssh_command("docker info", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Daemon Configuration"):
                output, error = run_ssh_command("docker system info --format '{{json .}}'", client)
                st.json(output) if not error else st.error(error)
        
        # Docker context
        st.markdown("---")
        st.subheader("Docker Context")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List Contexts"):
                output, error = run_ssh_command("docker context ls", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Show Current Context"):
                output, error = run_ssh_command("docker context show", client)
                st.code(output) if not error else st.error(error)
        
        # Docker plugins
        st.markdown("---")
        st.subheader("Docker Plugins")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List Plugins"):
                output, error = run_ssh_command("docker plugin ls", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Plugin Info"):
                plugin_name = st.text_input("Plugin Name", key="plugin_name")
                if st.button("Get Plugin Info") and plugin_name:
                    output, error = run_ssh_command(f"docker plugin inspect {plugin_name}", client)
                    st.json(output) if not error else st.error(error)

    # --- Advanced ---
    with tab7:
        st.subheader("Advanced Docker Operations")
        
        # Multi-stage builds
        st.markdown("---")
        st.subheader("Multi-stage Builds")
        
        build_context = st.text_input("Build Context", value=".", key="advanced_build_context")
        dockerfile = st.text_input("Dockerfile Path", value="./Dockerfile", key="advanced_dockerfile")
        target_stage = st.text_input("Target Stage", key="target_stage")
        final_image = st.text_input("Final Image Name", key="final_image")
        
        if st.button("Multi-stage Build") and build_context and dockerfile and target_stage and final_image:
            cmd = f"docker build -f {dockerfile} --target {target_stage} -t {final_image} {build_context}"
            with st.spinner(f"Building {final_image} with target {target_stage}..."):
                output, error = run_ssh_command(cmd, client)
                st.success(f"Multi-stage build completed: {final_image}") if not error else st.error(error)
        
        # Docker Swarm
        st.markdown("---")
        st.subheader("Docker Swarm")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Initialize Swarm"):
                output, error = run_ssh_command("docker swarm init", client)
                st.success("Swarm initialized.") if not error else st.error(error)
            
            if st.button("Leave Swarm"):
                output, error = run_ssh_command("docker swarm leave --force", client)
                st.success("Left swarm.") if not error else st.error(error)
        
        with col2:
            if st.button("Swarm Info"):
                output, error = run_ssh_command("docker info --format '{{.Swarm.LocalNodeState}}'", client)
                st.code(output) if not error else st.error(error)
            
            if st.button("List Swarm Nodes"):
                output, error = run_ssh_command("docker node ls", client)
                st.code(output) if not error else st.error(error)
        
        # Docker services
        st.markdown("---")
        st.subheader("Docker Services")
        
        service_image = st.text_input("Service Image", key="service_image")
        service_name = st.text_input("Service Name", key="service_name")
        service_replicas = st.number_input("Replicas", min_value=1, value=1, key="service_replicas")
        service_port = st.text_input("Port (host:container)", key="service_port")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Create Service") and service_image and service_name:
                cmd = f"docker service create --name {service_name} --replicas {service_replicas}"
                if service_port:
                    cmd += f" -p {service_port}"
                cmd += f" {service_image}"
                output, error = run_ssh_command(cmd, client)
                st.success(f"Service {service_name} created.") if not error else st.error(error)
        
        with col2:
            if st.button("List Services"):
                output, error = run_ssh_command("docker service ls", client)
                st.code(output) if not error else st.error(error)
        
        # Service operations
        if service_name:
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Scale Service"):
                    new_replicas = st.number_input("New Replicas", min_value=0, value=1, key="new_replicas")
                    if st.button("Scale"):
                        output, error = run_ssh_command(f"docker service scale {service_name}={new_replicas}", client)
                        st.success(f"Scaled {service_name} to {new_replicas} replicas.") if not error else st.error(error)
            
            with col2:
                if st.button("Remove Service"):
                    output, error = run_ssh_command(f"docker service rm {service_name}", client)
                    st.success(f"Service {service_name} removed.") if not error else st.error(error)
            
            with col3:
                if st.button("Service Logs"):
                    output, error = run_ssh_command(f"docker service logs {service_name}", client)
                    st.code(output) if not error else st.error(error)
        
        # Docker secrets
        st.markdown("---")
        st.subheader("Docker Secrets")
        
        secret_name = st.text_input("Secret Name", key="secret_name")
        secret_data = st.text_input("Secret Data", key="secret_data")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Create Secret") and secret_name and secret_data:
                output, error = run_ssh_command(f"echo '{secret_data}' | docker secret create {secret_name} -", client)
                st.success(f"Secret {secret_name} created.") if not error else st.error(error)
        
        with col2:
            if st.button("List Secrets"):
                output, error = run_ssh_command("docker secret ls", client)
                st.code(output) if not error else st.error(error)
        
        # Docker configs
        st.markdown("---")
        st.subheader("Docker Configs")
        
        config_name = st.text_input("Config Name", key="config_name")
        config_data = st.text_area("Config Data", key="config_data")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Create Config") and config_name and config_data:
                output, error = run_ssh_command(f"echo '{config_data}' | docker config create {config_name} -", client)
                st.success(f"Config {config_name} created.") if not error else st.error(error)
        
        with col2:
            if st.button("List Configs"):
                output, error = run_ssh_command("docker config ls", client)
                st.code(output) if not error else st.error(error)
        
        # Docker buildx
        st.markdown("---")
        st.subheader("Docker Buildx")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List Builders"):
                output, error = run_ssh_command("docker buildx ls", client)
                st.code(output) if not error else st.error(error)
        
        with col2:
            if st.button("Create Builder"):
                builder_name = st.text_input("Builder Name", key="builder_name")
                if st.button("Create") and builder_name:
                    output, error = run_ssh_command(f"docker buildx create --name {builder_name}", client)
                    st.success(f"Builder {builder_name} created.") if not error else st.error(error)
        
        # Docker registry
        st.markdown("---")
        st.subheader("Docker Registry")
        
        registry_url = st.text_input("Registry URL", value="localhost:5000", key="registry_url")
        image_to_push = st.text_input("Image to Push", key="image_to_push")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Tag for Registry") and image_to_push and registry_url:
                new_tag = f"{registry_url}/{image_to_push}"
                output, error = run_ssh_command(f"docker tag {image_to_push} {new_tag}", client)
                st.success(f"Tagged {image_to_push} as {new_tag}") if not error else st.error(error)
        
        with col2:
            if st.button("Push to Registry") and image_to_push and registry_url:
                push_tag = f"{registry_url}/{image_to_push}"
                output, error = run_ssh_command(f"docker push {push_tag}", client)
                st.success(f"Pushed {push_tag} to registry.") if not error else st.error(error)
        
        # Docker health checks
        st.markdown("---")
        st.subheader("Health Checks")
        
        health_container = st.text_input("Container for Health Check", key="health_container")
        if health_container:
            if st.button("Show Health Status"):
                output, error = run_ssh_command(f"docker inspect --format='{{{{.State.Health.Status}}}}' {health_container}", client)
                st.code(output) if not error else st.error(error)
            
            if st.button("Show Health Logs"):
                output, error = run_ssh_command(f"docker inspect --format='{{{{range .State.Health.Log}}}}{{.Output}}{{end}}' {health_container}", client)
                st.code(output) if not error else st.error(error)

    # --- Prompt-based ---
    with tab8:
        st.subheader("Prompt-based Docker Automation (SSH)")
        prompt = st.text_input("Describe your Docker task (e.g. 'list all containers', 'remove image nginx', 'start container myapp', 'prune unused images')", key="docker_ssh_prompt")
        if st.button("Automate Docker Task") and prompt:
            import re
            command = None
            # Safe prompt-to-command mapping for Docker
            if re.search(r"list.*containers", prompt, re.I):
                command = "docker ps -a"
            elif re.search(r"list.*images", prompt, re.I):
                command = "docker images"
            elif re.search(r"remove.*image ([\w:.-]+)", prompt, re.I):
                match = re.search(r"remove.*image ([\w:.-]+)", prompt, re.I)
                if match:
                    image = match.group(1)
                    command = f"docker rmi {image}"
            elif re.search(r"remove.*container ([\w-]+)", prompt, re.I):
                match = re.search(r"remove.*container ([\w-]+)", prompt, re.I)
                if match:
                    container = match.group(1)
                    command = f"docker rm -f {container}"
            elif re.search(r"start.*container ([\w-]+)", prompt, re.I):
                match = re.search(r"start.*container ([\w-]+)", prompt, re.I)
                if match:
                    container = match.group(1)
                    command = f"docker start {container}"
            elif re.search(r"stop.*container ([\w-]+)", prompt, re.I):
                match = re.search(r"stop.*container ([\w-]+)", prompt, re.I)
                if match:
                    container = match.group(1)
                    command = f"docker stop {container}"
            elif re.search(r"restart.*container ([\w-]+)", prompt, re.I):
                match = re.search(r"restart.*container ([\w-]+)", prompt, re.I)
                if match:
                    container = match.group(1)
                    command = f"docker restart {container}"
            elif re.search(r"prune.*images", prompt, re.I):
                command = "docker image prune -f"
            elif re.search(r"prune.*containers", prompt, re.I):
                command = "docker container prune -f"
            elif re.search(r"build.*image ([\w:.-]+)", prompt, re.I):
                match = re.search(r"build.*image ([\w:.-]+)", prompt, re.I)
                if match:
                    image = match.group(1)
                    dockerfile = st.text_input("Dockerfile Path for Build", value="./Dockerfile", key="dockerfile_path")
                    if st.button("Build Image Now"):
                        command = f"docker build -t {image} {dockerfile}"
            elif re.search(r"run.*container ([\w-]+) from image ([\w:.-]+)", prompt, re.I):
                match = re.search(r"run.*container ([\w-]+) from image ([\w:.-]+)", prompt, re.I)
                if match:
                    container, image = match.group(1), match.group(2)
                    ports = st.text_input("Port Mapping (host:container)", value="8080:80", key="docker_run_ports")
                    if st.button("Run Container Now"):
                        command = f"docker run -d --name {container} -p {ports} {image}"
            elif re.search(r"list.*networks", prompt, re.I):
                command = "docker network ls"
            elif re.search(r"create.*network ([\w-]+)", prompt, re.I):
                match = re.search(r"create.*network ([\w-]+)", prompt, re.I)
                if match:
                    network = match.group(1)
                    command = f"docker network create {network}"
            elif re.search(r"list.*volumes", prompt, re.I):
                command = "docker volume ls"
            elif re.search(r"create.*volume ([\w-]+)", prompt, re.I):
                match = re.search(r"create.*volume ([\w-]+)", prompt, re.I)
                if match:
                    volume = match.group(1)
                    command = f"docker volume create {volume}"
            elif re.search(r"system info", prompt, re.I):
                command = "docker system info"
            elif re.search(r"system prune", prompt, re.I):
                command = "docker system prune -f"
            else:
                command = prompt  # fallback: treat as raw command
            if command:
                output, error = run_ssh_command(command, client)
                if error:
                    st.error(error)
                else:
                    st.code(output, language="bash")
            else:
                st.warning("Could not interpret the prompt. Please try a different description.")
        if st.button("Disconnect (Docker SSH)"):
            st.session_state.docker_ssh_client.close()
            st.session_state.docker_ssh_connected = False
            st.success("Disconnected Successfully!")

def local_docker_section():
    """Local Docker management without SSH"""
    st.subheader("Local Docker Management")
    st.markdown("---")
    st.info("This section manages Docker on your local machine directly.")
    
    # Check if Docker is available
    success, output, error = run_command("docker --version")
    if not success:
        st.error("Docker is not installed or not accessible. Please install Docker first.")
        st.markdown("""
        **To install Docker:**
        - Windows: Download Docker Desktop from docker.com
        - Linux: `sudo apt-get install docker.io` or `sudo yum install docker`
        - macOS: Download Docker Desktop from docker.com
        """)
        return
    
    st.success(f"Docker is available: {output.strip()}")
    
    tab_names = ["Images", "Containers", "Networks", "Volumes", "Compose", "System"]
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(tab_names)
    
    # Images Tab
    with tab1:
        st.subheader("Docker Images")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("List All Images"):
                success, output, error = run_command("docker images")
                if success:
                    st.code(output)
                    log_command("Local Docker: Listed images")
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            if st.button("List Dangling Images"):
                success, output, error = run_command("docker images -f dangling=true")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        # Pull image
        st.markdown("---")
        pull_image = st.text_input("Pull Image (e.g., nginx:latest)")
        if st.button("Pull Image") and pull_image:
            with st.spinner(f"Pulling {pull_image}..."):
                success, output, error = run_command(f"docker pull {pull_image}")
                if success:
                    st.success(f"Successfully pulled {pull_image}")
                    log_command(f"Local Docker: Pulled {pull_image}")
                else:
                    st.error(f"Error: {error}")
        
        # Build image
        st.markdown("---")
        st.subheader("Build Image")
        build_name = st.text_input("Image Name (e.g., myapp:latest)")
        dockerfile_path = st.text_input("Dockerfile Path", value="./Dockerfile")
        
        if st.button("Build Image") and build_name:
            with st.spinner(f"Building {build_name}..."):
                success, output, error = run_command(f"docker build -t {build_name} -f {dockerfile_path} .")
                if success:
                    st.success(f"Successfully built {build_name}")
                    log_command(f"Local Docker: Built {build_name}")
                else:
                    st.error(f"Error: {error}")
    
    # Containers Tab
    with tab2:
        st.subheader("Docker Containers")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("List All Containers"):
                success, output, error = run_command("docker ps -a")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            if st.button("List Running Containers"):
                success, output, error = run_command("docker ps")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col3:
            if st.button("List Stopped Containers"):
                success, output, error = run_command("docker ps -f status=exited")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        # Run container
        st.markdown("---")
        st.subheader("Run Container")
        col1, col2 = st.columns(2)
        with col1:
            run_image = st.text_input("Image to Run")
            run_name = st.text_input("Container Name")
            run_ports = st.text_input("Port Mapping (host:container)", value="8080:80")
        
        with col2:
            run_volumes = st.text_input("Volume Mapping (host:container)")
            run_env = st.text_input("Environment Variables (KEY=value,KEY2=value2)")
            run_detached = st.checkbox("Run in Background", value=True)
        
        if st.button("Run Container") and run_image and run_name:
            cmd = f"docker run"
            if run_detached:
                cmd += " -d"
            cmd += f" --name {run_name}"
            if run_ports:
                cmd += f" -p {run_ports}"
            if run_volumes:
                cmd += f" -v {run_volumes}"
            if run_env:
                env_vars = run_env.split(',')
                for env_var in env_vars:
                    cmd += f" -e {env_var.strip()}"
            cmd += f" {run_image}"
            
            success, output, error = run_command(cmd)
            if success:
                st.success(f"Container {run_name} started successfully")
                log_command(f"Local Docker: Started container {run_name}")
            else:
                st.error(f"Error: {error}")
        
        # Container operations
        st.markdown("---")
        st.subheader("Container Operations")
        container_name = st.text_input("Container Name/ID for Operations")
        
        if container_name:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("Start"):
                    success, output, error = run_command(f"docker start {container_name}")
                    if success:
                        st.success(f"Started {container_name}")
                    else:
                        st.error(f"Error: {error}")
            
            with col2:
                if st.button("Stop"):
                    success, output, error = run_command(f"docker stop {container_name}")
                    if success:
                        st.success(f"Stopped {container_name}")
                    else:
                        st.error(f"Error: {error}")
            
            with col3:
                if st.button("Restart"):
                    success, output, error = run_command(f"docker restart {container_name}")
                    if success:
                        st.success(f"Restarted {container_name}")
                    else:
                        st.error(f"Error: {error}")
            
            with col4:
                if st.button("Remove"):
                    success, output, error = run_command(f"docker rm -f {container_name}")
                    if success:
                        st.success(f"Removed {container_name}")
                    else:
                        st.error(f"Error: {error}")
            
            # Container logs and stats
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Show Logs"):
                    success, output, error = run_command(f"docker logs {container_name}")
                    if success:
                        st.code(output)
                    else:
                        st.error(f"Error: {error}")
            
            with col2:
                if st.button("Show Stats"):
                    success, output, error = run_command(f"docker stats {container_name} --no-stream")
                    if success:
                        st.code(output)
                    else:
                        st.error(f"Error: {error}")
    
    # Networks Tab
    with tab3:
        st.subheader("Docker Networks")
        
        if st.button("List Networks"):
            success, output, error = run_command("docker network ls")
            if success:
                st.code(output)
            else:
                st.error(f"Error: {error}")
        
        # Create network
        st.markdown("---")
        network_name = st.text_input("Network Name")
        network_driver = st.selectbox("Network Driver", ["bridge", "host", "overlay"])
        
        if st.button("Create Network") and network_name:
            cmd = f"docker network create"
            if network_driver != "bridge":
                cmd += f" --driver {network_driver}"
            cmd += f" {network_name}"
            
            success, output, error = run_command(cmd)
            if success:
                st.success(f"Created network {network_name}")
                log_command(f"Local Docker: Created network {network_name}")
            else:
                st.error(f"Error: {error}")
    
    # Volumes Tab
    with tab4:
        st.subheader("Docker Volumes")
        
        if st.button("List Volumes"):
            success, output, error = run_command("docker volume ls")
            if success:
                st.code(output)
            else:
                st.error(f"Error: {error}")
        
        # Create volume
        st.markdown("---")
        volume_name = st.text_input("Volume Name")
        
        if st.button("Create Volume") and volume_name:
            success, output, error = run_command(f"docker volume create {volume_name}")
            if success:
                st.success(f"Created volume {volume_name}")
                log_command(f"Local Docker: Created volume {volume_name}")
            else:
                st.error(f"Error: {error}")
    
    # Compose Tab
    with tab5:
        st.subheader("Docker Compose")
        
        compose_file = st.text_input("Compose File Path", value="./docker-compose.yml")
        
        if compose_file:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Compose Up"):
                    with st.spinner("Starting services..."):
                        success, output, error = run_command(f"docker compose -f {compose_file} up -d")
                        if success:
                            st.success("Services started successfully")
                            log_command(f"Local Docker: Compose up")
                        else:
                            st.error(f"Error: {error}")
                
                if st.button("Compose Down"):
                    success, output, error = run_command(f"docker compose -f {compose_file} down")
                    if success:
                        st.success("Services stopped successfully")
                        log_command(f"Local Docker: Compose down")
                    else:
                        st.error(f"Error: {error}")
            
            with col2:
                if st.button("Compose Build"):
                    with st.spinner("Building services..."):
                        success, output, error = run_command(f"docker compose -f {compose_file} build")
                        if success:
                            st.success("Services built successfully")
                        else:
                            st.error(f"Error: {error}")
                
                if st.button("Compose Logs"):
                    success, output, error = run_command(f"docker compose -f {compose_file} logs")
                    if success:
                        st.code(output)
                    else:
                        st.error(f"Error: {error}")
    
    # System Tab
    with tab6:
        st.subheader("Docker System")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("System Info"):
                success, output, error = run_command("docker system info")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
            
            if st.button("System Disk Usage"):
                success, output, error = run_command("docker system df")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            if st.button("System Prune"):
                success, output, error = run_command("docker system prune -f")
                if success:
                    st.success("System pruned successfully")
                    log_command("Local Docker: System prune")
                else:
                    st.error(f"Error: {error}")
            
            if st.button("Prune All"):
                success, output, error = run_command("docker system prune -a -f")
                if success:
                    st.success("All unused data pruned successfully")
                    log_command("Local Docker: Prune all")
                else:
                    st.error(f"Error: {error}")

def jenkins_section():
    st.subheader("⚙️ Jenkins Automation")
    
    # Jenkins configuration
    st.subheader("🔧 Jenkins Configuration")
    jenkins_url = st.text_input("Jenkins URL:", value="http://localhost:8080")
    username = st.text_input("Username:")
    api_token = st.text_input("API Token:", type="password")
    
    if st.button("🔗 Test Connection"):
        if jenkins_url and username and api_token:
            try:
                response = requests.get(f"{jenkins_url}/api/json", 
                                      auth=(username, api_token), 
                                      timeout=10)
                if response.status_code == 200:
                    st.success("✅ Jenkins connection successful!")
                    st.session_state.jenkins_config = {
                        'url': jenkins_url,
                        'username': username,
                        'api_token': api_token
                    }
                else:
                    st.error(f"Connection failed: {response.status_code}")
            except Exception as e:
                st.error(f"Connection error: {e}")
        else:
            st.warning("Please provide Jenkins URL, username, and API token")
    
    # Jenkins operations
    if 'jenkins_config' in st.session_state:
        config = st.session_state.jenkins_config
        
        tab1, tab2, tab3, tab4 = st.tabs(["Jobs", "Builds", "Dashboard", "Advanced Tasks"])
        
        with tab1:
            st.subheader("📋 Jenkins Jobs")
            
            if st.button("🔄 Refresh Jobs"):
                try:
                    response = requests.get(f"{config['url']}/api/json?tree=jobs[name,url,color,builds[number,result,timestamp]]", 
                                          auth=(config['username'], config['api_token']))
                    if response.status_code == 200:
                        jobs_data = response.json()
                        st.session_state.jenkins_jobs = jobs_data['jobs']
                        st.success("Jobs refreshed!")
                    else:
                        st.error("Failed to fetch jobs")
                except Exception as e:
                    st.error(f"Error: {e}")
            
            if 'jenkins_jobs' in st.session_state:
                jobs = st.session_state.jenkins_jobs
                
                for job in jobs:
                    with st.expander(f"📋 {job['name']} - {job.get('color', 'N/A')}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if st.button(f"▶️ Build {job['name']}", key=f"build_{job['name']}"):
                                try:
                                    response = requests.post(f"{job['url']}build", 
                                                          auth=(config['username'], config['api_token']))
                                    if response.status_code in [200, 201]:
                                        st.success(f"Build triggered for {job['name']}!")
                                        log_command(f"Jenkins: Triggered build for {job['name']}")
                                    else:
                                        st.error(f"Failed to trigger build: {response.status_code}")
                                except Exception as e:
                                    st.error(f"Error: {e}")
                        
                        with col2:
                            if st.button(f"📊 View {job['name']}", key=f"view_{job['name']}"):
                                st.write(f"Job URL: {job['url']}")
                                if 'builds' in job and job['builds']:
                                    st.write("Recent builds:")
                                    for build in job['builds'][:5]:
                                        st.write(f"- Build #{build['number']}: {build.get('result', 'N/A')}")
        
        with tab2:
            st.subheader("🚀 Build Management")
            
            job_name = st.text_input("Job Name for Build Operations:")
            if job_name:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("▶️ Trigger Build"):
                        try:
                            response = requests.post(f"{config['url']}/job/{job_name}/build", 
                                                  auth=(config['username'], config['api_token']))
                            if response.status_code in [200, 201]:
                                st.success(f"Build triggered for {job_name}!")
                                log_command(f"Jenkins: Triggered build for {job_name}")
                            else:
                                st.error(f"Failed to trigger build: {response.status_code}")
                        except Exception as e:
                            st.error(f"Error: {e}")
                
                with col2:
                    if st.button("⏸️ Stop Build"):
                        try:
                            response = requests.post(f"{config['url']}/job/{job_name}/lastBuild/stop", 
                                                  auth=(config['username'], config['api_token']))
                            if response.status_code == 200:
                                st.success(f"Build stopped for {job_name}!")
                            else:
                                st.error(f"Failed to stop build: {response.status_code}")
                        except Exception as e:
                            st.error(f"Error: {e}")
                
                with col3:
                    if st.button("📋 Build History"):
                        try:
                            response = requests.get(f"{config['url']}/job/{job_name}/api/json?tree=builds[number,result,timestamp,duration]", 
                                                  auth=(config['username'], config['api_token']))
                            if response.status_code == 200:
                                build_data = response.json()
                                if 'builds' in build_data:
                                    st.write("Build History:")
                                    for build in build_data['builds'][:10]:
                                        st.write(f"- Build #{build['number']}: {build.get('result', 'N/A')} ({build.get('duration', 0)}ms)")
                            else:
                                st.error(f"Failed to fetch build history: {response.status_code}")
                        except Exception as e:
                            st.error(f"Error: {e}")
        
        with tab3:
            st.subheader("📊 Jenkins Dashboard")
            
            if st.button("📊 Get System Info"):
                try:
                    response = requests.get(f"{config['url']}/api/json", 
                                          auth=(config['username'], config['api_token']))
                    if response.status_code == 200:
                        system_info = response.json()
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Jobs", system_info.get('numJobs', 'N/A'))
                        with col2:
                            st.metric("Total Executors", system_info.get('numExecutors', 'N/A'))
                        with col3:
                            st.metric("Busy Executors", system_info.get('busyExecutors', 'N/A'))
                        with col4:
                            st.metric("Queue Length", system_info.get('queueLength', 'N/A'))
                        
                        st.json(system_info)
                    else:
                        st.error(f"Failed to fetch system info: {response.status_code}")
                except Exception as e:
                    st.error(f"Error: {e}")
        
        with tab4:
            st.subheader("Advanced Jenkins Tasks")
            
            task_option = st.selectbox("Select Advanced Task:", [
                "Create Jenkins Blog/Case Study",
                "Install Docker and Launch Container",
                "Launch Kubernetes Pods and Expose",
                "Setup Multi-Node Kubernetes Cluster",
                "Create Communication Job (Email/SMS/WhatsApp)",
                "Create YouTube Analytics Job"
            ])
            
            if task_option == "Create Jenkins Blog/Case Study":
                create_jenkins_blog_job(config)
            elif task_option == "Install Docker and Launch Container":
                create_docker_jenkins_job(config)
            elif task_option == "Launch Kubernetes Pods and Expose":
                create_kubernetes_jenkins_job(config)
            elif task_option == "Setup Multi-Node Kubernetes Cluster":
                create_multi_node_k8s_job(config)
            elif task_option == "Create Communication Job (Email/SMS/WhatsApp)":
                create_communication_jenkins_job(config)
            elif task_option == "Create YouTube Analytics Job":
                create_youtube_analytics_job(config)

def create_jenkins_blog_job(config):
    st.subheader("Create Jenkins Blog/Case Study Job")
    
    job_name = st.text_input("Job Name:", value="jenkins-blog-generator")
    blog_topic = st.text_input("Blog Topic:", value="How companies use Jenkins for CI/CD")
    
    if st.button("Create Blog Job"):
        try:
            # Create Jenkins job XML configuration
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Automated blog generation about Jenkins usage in companies</description>
    <triggers>
        <hudson.triggers.TimerTrigger>
            <spec>0 9 * * 1</spec>
        </hudson.triggers.TimerTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Generating blog post about: {blog_topic}"

# Create blog content
cat &gt; jenkins_blog.md &lt;&lt; 'EOF'
# {blog_topic}

## Introduction
Jenkins has become a cornerstone of modern DevOps practices, enabling companies to automate their software delivery pipelines.

## Key Benefits Companies Get from Jenkins

### 1. Continuous Integration
- Automated code builds and testing
- Early bug detection
- Improved code quality

### 2. Continuous Deployment
- Automated deployment to various environments
- Reduced manual errors
- Faster time to market

### 3. Pipeline as Code
- Version-controlled CI/CD pipelines
- Reproducible builds
- Infrastructure as Code integration

## Real-World Examples

### Netflix
- Uses Jenkins for microservices deployment
- Handles thousands of builds daily
- Automated testing across multiple environments

### Facebook
- Jenkins for mobile app deployment
- Automated testing for iOS and Android
- Continuous delivery to app stores

### Amazon
- Jenkins for AWS service deployment
- Automated infrastructure provisioning
- Multi-region deployment automation

## Best Practices
1. Use Pipeline as Code
2. Implement proper security
3. Regular backup and maintenance
4. Monitor and optimize performance

## Conclusion
Jenkins continues to be a vital tool for companies implementing DevOps practices, providing flexibility, scalability, and reliability in software delivery pipelines.
EOF

echo "Blog post generated successfully!"
echo "Content saved to jenkins_blog.md"
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>*.md</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            # Create the job in Jenkins
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"Blog job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created blog job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating blog job: {e}")

def create_docker_jenkins_job(config):
    st.subheader("Create Docker Installation and Container Launch Job")
    
    job_name = st.text_input("Job Name:", value="docker-install-and-launch")
    container_image = st.text_input("Container Image:", value="nginx:latest")
    container_name = st.text_input("Container Name:", value="web-app")
    port_mapping = st.text_input("Port Mapping:", value="8080:80")
    
    if st.button("Create Docker Job"):
        try:
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Install Docker and launch container automatically</description>
    <triggers>
        <hudson.triggers.SCMTrigger>
            <spec>H/15 * * * *</spec>
        </hudson.triggers.SCMTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Installing Docker..."

# Install Docker
if ! command -v docker &gt; /dev/null; then
    echo "Docker not found. Installing..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    echo "Docker installed successfully!"
else
    echo "Docker already installed"
fi

# Start Docker service
sudo systemctl start docker
sudo systemctl enable docker

# Pull the specified image
echo "Pulling image: {container_image}"
docker pull {container_image}

# Stop and remove existing container if it exists
docker stop {container_name} 2&gt;/dev/null || true
docker rm {container_name} 2&gt;/dev/null || true

# Launch new container
echo "Launching container: {container_name}"
docker run -d --name {container_name} -p {port_mapping} {container_image}

# Verify container is running
if docker ps | grep -q {container_name}; then
    echo "Container {container_name} is running successfully!"
    echo "Access the application at: http://localhost:{port_mapping.split(':')[0]}"
else
    echo "Failed to start container {container_name}"
    exit 1
fi
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>*.log</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"Docker job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created Docker job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating Docker job: {e}")

def create_kubernetes_jenkins_job(config):
    st.subheader("Create Kubernetes Pod Launch and Service Exposure Job")
    
    job_name = st.text_input("Job Name:", value="k8s-pod-launch")
    pod_name = st.text_input("Pod Name:", value="web-app-pod")
    image = st.text_input("Container Image:", value="nginx:latest")
    service_name = st.text_input("Service Name:", value="web-app-service")
    service_port = st.text_input("Service Port:", value="80")
    node_port = st.text_input("Node Port:", value="30080")
    
    if st.button("Create Kubernetes Job"):
        try:
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Launch Kubernetes pods and expose them as services</description>
    <triggers>
        <hudson.triggers.TimerTrigger>
            <spec>0 */6 * * *</spec>
        </hudson.triggers.TimerTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Creating Kubernetes pod and service..."

# Create pod YAML
cat &gt; pod.yaml &lt;&lt; EOF
apiVersion: v1
kind: Pod
metadata:
  name: {pod_name}
  labels:
    app: web-app
spec:
  containers:
  - name: web-app
    image: {image}
    ports:
    - containerPort: 80
EOF

# Create service YAML
cat &gt; service.yaml &lt;&lt; EOF
apiVersion: v1
kind: Service
metadata:
  name: {service_name}
spec:
  type: NodePort
  selector:
    app: web-app
  ports:
  - port: {service_port}
    targetPort: 80
    nodePort: {node_port}
EOF

# Apply configurations
kubectl apply -f pod.yaml
kubectl apply -f service.yaml

# Wait for pod to be ready
echo "Waiting for pod to be ready..."
kubectl wait --for=condition=ready pod/{pod_name} --timeout=300s

# Get service information
echo "Service created successfully!"
kubectl get service {service_name}
kubectl get pods -l app=web-app

echo "Application accessible at: http://localhost:{node_port}"
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>*.yaml</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"Kubernetes job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created Kubernetes job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating Kubernetes job: {e}")

def create_multi_node_k8s_job(config):
    st.subheader("Create Multi-Node Kubernetes Cluster Setup Job")
    
    job_name = st.text_input("Job Name:", value="multi-node-k8s-cluster")
    master_ip = st.text_input("Master Node IP:", value="192.168.1.10")
    worker_ips = st.text_input("Worker Node IPs (comma-separated):", value="192.168.1.11,192.168.1.12")
    
    if st.button("Create Multi-Node Cluster Job"):
        try:
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Automatically setup multi-node Kubernetes cluster</description>
    <triggers>
        <hudson.triggers.TimerTrigger>
            <spec>0 2 * * 0</spec>
        </hudson.triggers.TimerTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Setting up multi-node Kubernetes cluster..."

# Master node setup
echo "Configuring master node: {master_ip}"
ssh root@{master_ip} &lt;&lt; 'EOF'
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
systemctl start docker
systemctl enable docker

# Install kubeadm, kubelet, kubectl
curl -s https://packages.cloud.google.com/apt/doc/apt-key.gpg | apt-key add -
echo "deb https://apt.kubernetes.io/ kubernetes-xenial main" &gt; /etc/apt/sources.list.d/kubernetes.list
apt-get update
apt-get install -y kubelet kubeadm kubectl
apt-mark hold kubelet kubeadm kubectl

# Initialize cluster
kubeadm init --pod-network-cidr=10.244.0.0/16

# Setup kubectl for root user
mkdir -p $HOME/.kube
cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
chown $(id -u):$(id -g) $HOME/.kube/config

# Install CNI (Flannel)
kubectl apply -f https://raw.githubusercontent.com/coreos/flannel/master/Documentation/kube-flannel.yml
EOF

# Get join command from master
JOIN_CMD=$(ssh root@{master_ip} "kubeadm token create --print-join-command")

# Setup worker nodes
IFS=',' read -ra WORKER_IPS &lt;&lt;&lt; "{worker_ips}"
for worker_ip in "${{WORKER_IPS[@]}}"; do
    echo "Configuring worker node: $worker_ip"
    ssh root@$worker_ip &lt;&lt; EOF
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
systemctl start docker
systemctl enable docker

# Install kubeadm, kubelet, kubectl
curl -s https://packages.cloud.google.com/apt/doc/apt-key.gpg | apt-key add -
echo "deb https://apt.kubernetes.io/ kubernetes-xenial main" &gt; /etc/apt/sources.list.d/kubernetes.list
apt-get update
apt-get install -y kubelet kubeadm kubectl
apt-mark hold kubelet kubeadm kubectl

# Join cluster
$JOIN_CMD
EOF
done

echo "Multi-node Kubernetes cluster setup completed!"
echo "Master node: {master_ip}"
echo "Worker nodes: {worker_ips}"
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>*.log</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"Multi-node cluster job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created multi-node cluster job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating multi-node cluster job: {e}")

def create_communication_jenkins_job(config):
    st.subheader("Create Communication Job (Email/SMS/WhatsApp)")
    
    job_name = st.text_input("Job Name:", value="communication-automation")
    email_recipient = st.text_input("Email Recipient:", value="admin@company.com")
    sms_number = st.text_input("SMS Number:", value="+1234567890")
    whatsapp_number = st.text_input("WhatsApp Number:", value="+1234567890")
    youtube_url = st.text_input("YouTube Video URL:", value="https://www.youtube.com/watch?v=example")
    
    if st.button("Create Communication Job"):
        try:
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Automated communication job for email, SMS, WhatsApp, and YouTube download</description>
    <triggers>
        <hudson.triggers.TimerTrigger>
            <spec>0 8 * * 1-5</spec>
        </hudson.triggers.TimerTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Starting communication automation..."

# Install required tools
pip3 install requests twilio yt-dlp

# Send Email
echo "Sending email..."
python3 &lt;&lt; 'EOF'
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Email configuration
sender_email = "jenkins@company.com"
sender_password = "your_password"
receiver_email = "{email_recipient}"

# Create message
msg = MIMEMultipart()
msg['From'] = sender_email
msg['To'] = receiver_email
msg['Subject'] = "Jenkins Automation Report"

body = "This is an automated email from Jenkins pipeline.\\n\\nBuild Status: SUCCESS\\nTimestamp: $(date)\\n\\nBest regards,\\nJenkins Automation System"

msg.attach(MIMEText(body, 'plain'))

# Send email
try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(sender_email, sender_password)
    text = msg.as_string()
    server.sendmail(sender_email, receiver_email, text)
    server.quit()
    print("Email sent successfully!")
except Exception as e:
    print(f"Email error: {{e}}")
EOF

# Send SMS using Twilio
echo "Sending SMS..."
python3 &lt;&lt; 'EOF'
from twilio.rest import Client

# Twilio configuration
account_sid = 'your_account_sid'
auth_token = 'your_auth_token'
client = Client(account_sid, auth_token)

try:
    message = client.messages.create(
        body="Jenkins automation completed successfully! Build: $BUILD_NUMBER",
        from_='+1234567890',
        to='{sms_number}'
    )
    print(f"SMS sent: {{message.sid}}")
except Exception as e:
    print(f"SMS error: {{e}}")
EOF

# Download YouTube video
echo "Downloading YouTube video..."
yt-dlp -f "best[height&lt;=720]" -o "videos/%(title)s.%(ext)s" "{youtube_url}"

# Send WhatsApp message (using Twilio)
echo "Sending WhatsApp message..."
python3 &lt;&lt; 'EOF'
from twilio.rest import Client

# Twilio configuration
account_sid = 'your_account_sid'
auth_token = 'your_auth_token'
client = Client(account_sid, auth_token)

try:
    message = client.messages.create(
        body="Jenkins automation completed! YouTube video downloaded successfully.",
        from_='whatsapp:+14155238886',
        to='whatsapp:{whatsapp_number}'
    )
    print(f"WhatsApp message sent: {{message.sid}}")
except Exception as e:
    print(f"WhatsApp error: {{e}}")
EOF

echo "Communication automation completed!"
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>videos/*</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"Communication job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created communication job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating communication job: {e}")

def create_youtube_analytics_job(config):
    st.subheader("Create YouTube Analytics Job")
    
    job_name = st.text_input("Job Name:", value="youtube-analytics")
    video_url = st.text_input("YouTube Video URL:", value="https://www.youtube.com/watch?v=example")
    api_key = st.text_input("YouTube API Key:", value="your_youtube_api_key")
    
    if st.button("Create YouTube Analytics Job"):
        try:
            job_xml = f"""<?xml version='1.1' encoding='UTF-8'?>
<project>
    <description>Automated YouTube video analytics retrieval</description>
    <triggers>
        <hudson.triggers.TimerTrigger>
            <spec>0 */2 * * *</spec>
        </hudson.triggers.TimerTrigger>
    </triggers>
    <builders>
        <hudson.tasks.Shell>
            <command>#!/bin/bash
echo "Retrieving YouTube video analytics..."

# Install required tools
pip3 install google-api-python-client requests

# Extract video ID from URL
VIDEO_ID=$(echo "{video_url}" | grep -o 'v=[^&]*' | cut -d'=' -f2)

# Create Python script for analytics
cat &gt; youtube_analytics.py &lt;&lt; 'EOF'
import os
import json
from datetime import datetime
from googleapiclient.discovery import build

# YouTube API configuration
API_KEY = '{api_key}'
VIDEO_ID = '{video_url}'.split('v=')[1].split('&')[0]

def get_video_stats():
    youtube = build('youtube', 'v3', developerKey=API_KEY)
    
    try:
        # Get video statistics
        request = youtube.videos().list(
            part='statistics,snippet',
            id=VIDEO_ID
        )
        response = request.execute()
        
        if response['items']:
            video = response['items'][0]
            stats = video['statistics']
            snippet = video['snippet']
            
            analytics_data = {{
                'video_id': VIDEO_ID,
                'title': snippet['title'],
                'channel': snippet['channelTitle'],
                'published_at': snippet['publishedAt'],
                'views': stats.get('viewCount', '0'),
                'likes': stats.get('likeCount', '0'),
                'dislikes': stats.get('dislikeCount', '0'),
                'comments': stats.get('commentCount', '0'),
                'timestamp': datetime.now().isoformat()
            }}
            
            # Save to file
            with open('youtube_analytics.json', 'w') as f:
                json.dump(analytics_data, f, indent=2)
            
            print(f"Video: {{analytics_data['title']}}")
            print(f"Views: {{analytics_data['views']}}")
            print(f"Likes: {{analytics_data['likes']}}")
            print(f"Comments: {{analytics_data['comments']}}")
            
            return analytics_data
        else:
            print("Video not found")
            return None
            
    except Exception as e:
        print(f"Error: {{e}}")
        return None

if __name__ == "__main__":
    get_video_stats()
EOF

# Run analytics script
python3 youtube_analytics.py

# Create HTML report
cat &gt; analytics_report.html &lt;&lt; 'EOF'
&lt;!DOCTYPE html&gt;
&lt;html&gt;
&lt;head&gt;
    &lt;title&gt;YouTube Analytics Report&lt;/title&gt;
    &lt;style&gt;
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .metric {{ background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }}
        .header {{ background: #007cba; color: white; padding: 20px; border-radius: 5px; }}
    &lt;/style&gt;
&lt;/head&gt;
&lt;body&gt;
    &lt;div class="header"&gt;
        &lt;h1&gt;YouTube Analytics Report&lt;/h1&gt;
        &lt;p&gt;Generated on: $(date)&lt;/p&gt;
    &lt;/div&gt;
    
    &lt;div id="analytics-content"&gt;
        &lt;!-- Analytics data will be inserted here --&gt;
    &lt;/div&gt;
    
    &lt;script&gt;
        // Load and display analytics data
        fetch('youtube_analytics.json')
            .then(response =&gt; response.json())
            .then(data =&gt; {{
                document.getElementById('analytics-content').innerHTML = `
                    &lt;div class="metric"&gt;
                        &lt;h3&gt;${{data.title}}&lt;/h3&gt;
                        &lt;p&gt;Channel: ${{data.channel}}&lt;/p&gt;
                        &lt;p&gt;Views: ${{data.views}}&lt;/p&gt;
                        &lt;p&gt;Likes: ${{data.likes}}&lt;/p&gt;
                        &lt;p&gt;Comments: ${{data.comments}}&lt;/p&gt;
                    &lt;/div&gt;
                `;
            }});
    &lt;/script&gt;
&lt;/body&gt;
&lt;/html&gt;
EOF

echo "YouTube analytics retrieved and report generated!"
            </command>
        </hudson.tasks.Shell>
    </builders>
    <publishers>
        <hudson.tasks.ArtifactArchiver>
            <artifacts>*.json,*.html</artifacts>
            <allowEmptyArchive>false</allowEmptyArchive>
        </hudson.tasks.ArtifactArchiver>
    </publishers>
</project>"""
            
            response = requests.post(
                f"{config['url']}/createItem?name={job_name}",
                auth=(config['username'], config['api_token']),
                headers={'Content-Type': 'application/xml'},
                data=job_xml
            )
            
            if response.status_code in [200, 201]:
                st.success(f"YouTube analytics job '{job_name}' created successfully!")
                log_command(f"Jenkins: Created YouTube analytics job {job_name}")
            else:
                st.error(f"Failed to create job: {response.status_code}")
                
        except Exception as e:
            st.error(f"Error creating YouTube analytics job: {e}")

def kubernetes_section():
    st.subheader("☸️ Kubernetes Management")
    
    # Check if kubectl is available
    success, output, error = run_command("kubectl version --client")
    if not success:
        st.error("❌ kubectl not found. Please install kubectl to use Kubernetes features.")
        st.info("Install kubectl from: https://kubernetes.io/docs/tasks/tools/install-kubectl/")
        return
    
    st.success("✅ kubectl found!")
    
    # Create tabs for different K8s operations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Resources", "🚀 Deployments", "🌐 Services", "💾 ConfigMaps & Secrets", "📊 Monitoring"
    ])
    
    with tab1:
        st.subheader("📋 Kubernetes Resources")
        
        resource_type = st.selectbox("Resource Type:", [
            "pods", "deployments", "services", "configmaps", "secrets", "nodes", "namespaces"
        ])
        
        namespace = st.text_input("Namespace (leave empty for all):", value="default")
        
        if st.button(f"📋 List {resource_type}"):
            cmd = f"kubectl get {resource_type}"
            if namespace:
                cmd += f" -n {namespace}"
            cmd += " -o wide"
            
            success, output, error = run_command(cmd)
            if success:
                st.code(output)
                log_command(f"Kubernetes: Listed {resource_type}")
            else:
                st.error(f"Error: {error}")
    
    with tab2:
        st.subheader("🚀 Deployment Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Deployments")
            if st.button("📋 List Deployments"):
                success, output, error = run_command("kubectl get deployments -o wide")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            st.subheader("🔧 Scale Deployment")
            deployment_name = st.text_input("Deployment Name:")
            replicas = st.number_input("Number of Replicas:", min_value=0, max_value=10, value=1)
            
            if st.button("⚖️ Scale"):
                if deployment_name:
                    success, output, error = run_command(f"kubectl scale deployment {deployment_name} --replicas={replicas}")
                    if success:
                        st.success(f"Scaled {deployment_name} to {replicas} replicas!")
                        log_command(f"Kubernetes: Scaled deployment {deployment_name} to {replicas} replicas")
                    else:
                        st.error(f"Error: {error}")
                else:
                    st.warning("Please provide deployment name")
        
        # Deploy from YAML
        st.subheader("📄 Deploy from YAML")
        yaml_content = st.text_area("Paste your YAML configuration:", height=200)
        
        if st.button("🚀 Deploy"):
            if yaml_content:
                # Save YAML to temporary file
                with open("temp_deployment.yaml", "w") as f:
                    f.write(yaml_content)
                
                success, output, error = run_command("kubectl apply -f temp_deployment.yaml")
                if success:
                    st.success("Deployment applied successfully!")
                    log_command("Kubernetes: Applied deployment from YAML")
                else:
                    st.error(f"Error: {error}")
                
                # Clean up
                os.remove("temp_deployment.yaml")
            else:
                st.warning("Please provide YAML content")
    
    with tab3:
        st.subheader("🌐 Service Management")
        
        if st.button("📋 List Services"):
            success, output, error = run_command("kubectl get services -o wide")
            if success:
                st.code(output)
            else:
                st.error(f"Error: {error}")
        
        # Create service
        st.subheader("🌐 Create Service")
        service_name = st.text_input("Service Name:")
        service_type = st.selectbox("Service Type:", ["ClusterIP", "NodePort", "LoadBalancer"])
        port = st.number_input("Port:", min_value=1, max_value=65535, value=80)
        target_port = st.number_input("Target Port:", min_value=1, max_value=65535, value=80)
        
        if st.button("🌐 Create Service"):
            if service_name:
                cmd = f"kubectl expose deployment {service_name} --type={service_type} --port={port} --target-port={target_port}"
                success, output, error = run_command(cmd)
                if success:
                    st.success(f"Service {service_name} created!")
                    log_command(f"Kubernetes: Created service {service_name}")
                else:
                    st.error(f"Error: {error}")
            else:
                st.warning("Please provide service name")
    
    with tab4:
        st.subheader("💾 ConfigMaps & Secrets")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 ConfigMaps")
            if st.button("📋 List ConfigMaps"):
                success, output, error = run_command("kubectl get configmaps")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            st.subheader("🔐 Secrets")
            if st.button("📋 List Secrets"):
                success, output, error = run_command("kubectl get secrets")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
    
    with tab5:
        st.subheader("📊 Kubernetes Monitoring")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Node Status"):
                success, output, error = run_command("kubectl get nodes -o wide")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        with col2:
            if st.button("📊 Pod Status"):
                success, output, error = run_command("kubectl get pods -o wide")
                if success:
                    st.code(output)
                else:
                    st.error(f"Error: {error}")
        
        # Resource usage
        st.subheader("📈 Resource Usage")
        if st.button("📈 Top Pods"):
            success, output, error = run_command("kubectl top pods")
            if success:
                st.code(output)
            else:
                st.error(f"Error: {error}")
        
        if st.button("📈 Top Nodes"):
            success, output, error = run_command("kubectl top nodes")
            if success:
                st.code(output)
            else:
                st.error(f"Error: {error}")
