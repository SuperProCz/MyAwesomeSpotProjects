# Spot Robot Projects

Two independent projects for controlling and interacting with a Boston Dynamics Spot robot.

---

## spot_controller/

A Flask web app (and terminal CLI) for manually controlling Spot in real time.

**What it does:**
- Connects to Spot over the local network and takes lease control
- Exposes a web UI (`templates/index.html`) served at `http://<host>:4444/index`
- Accepts commands via HTTP POST: sit, lay down, stand up, walk (forward/back/left/right), rotate, bark, twerk, swing tail
- Also runs a terminal input loop alongside the web server so you can type commands directly
- Includes a touch sensor thread that reads a GPIO pin (Raspberry Pi) to trigger sit/stand via physical touch
- `stitch_front_images.py` is a standalone utility that stitches Spot's two front fisheye cameras into a single view using OpenGL/pygame

**Files:**
| File | Purpose |
|------|---------|
| `app.py` | Flask web server; routes HTTP commands to robot actions |
| `command.py` | Robot SDK setup, command functions (sit, walk, bark, etc.), touch sensor loop |
| `stitch_front_images.py` | Stitches front-left and front-right fisheye camera feeds into one view |
| `shader_vert.glsl` | OpenGL vertex shader used by `stitch_front_images.py` |
| `shader_frag.glsl` | OpenGL fragment shader used by `stitch_front_images.py` |
| `bark.mp3` | Audio file played when bark command is issued |
| `requirements.txt` | Python dependencies (bosdyn-client, Pillow, pygame, pyopengl) |
| `templates/index.html` | Web UI with buttons for each robot command |

**Run the web controller:**
```bash
cd spot_controller
pip install -r requirements.txt
python app.py
```

**Run the camera stitcher:**
```bash
cd spot_controller
python stitch_front_images.py <ROBOT_IP>
```

---

## fetch/

Autonomous ball-fetching pipeline. Spot detects a ball (or dog toy) using a TensorFlow object detection model, walks to it, and picks it up with its arm.

**What it does:**
- A TensorFlow model server (`network_compute_server.py`) runs on a separate machine, receives images from Spot, runs object detection, and commands the robot to walk to and fetch the detected object
- `fetch.py` is an alternative fetch client using Boston Dynamics' NetworkComputeBridge API to offload ML inference
- `fetch_roboarm.py` handles fetch with Spot's robotic arm (grasp planning and execution)
- Supporting scripts handle training data collection and model training

**Files:**
| File | Purpose |
|------|---------|
| `network_compute_server.py` | gRPC server: runs TF object detection, estimates depth, commands Spot to fetch the object |
| `fetch.py` | Fetch client using NetworkComputeBridge; finds dog toy and triggers arm grasp |
| `fetch_roboarm.py` | Fetch with arm: locates object via ML bounding box, plans and executes grasp |
| `capture_image.py` | Captures and saves labeled images from Spot cameras for training data |
| `eval.py` | Runs a saved TF model on a live Spot camera image and displays detections |
| `image_viewer.py` | Live viewer for any Spot camera source |
| `generate_tfrecord.py` | Converts LabelImg XML annotations to TFRecord format for training |
| `split_dataset.py` | Splits annotated dataset into train/test sets |
| `model_main_tf2.py` | TF2 training script (from TensorFlow Object Detection API) |
| `pre-trained-models/` | Pre-trained SSD ResNet50 checkpoint used as a starting point for fine-tuning |

**Typical workflow:**
1. Collect training images: `python capture_image.py <ROBOT_IP> --folder ./images`
2. Annotate images with [LabelImg](https://github.com/HumanSignal/labelImg)
3. Split dataset: `python split_dataset.py -l ./images -o ./dataset`
4. Generate TFRecords: `python generate_tfrecord.py -x ./dataset/train -l labels.pbtxt -o train.record`
5. Train: `python model_main_tf2.py --model_dir=./model --pipeline_config_path=pipeline.config`
6. Run the server: `python network_compute_server.py -m ./model labels.pbtxt -n fetch-server <ROBOT_IP>`
7. Run fetch: `python fetch.py -s fetch-server -m <model_name> <ROBOT_IP>`
