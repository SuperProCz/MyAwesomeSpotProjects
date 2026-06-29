from flask import Flask, redirect, url_for, request, render_template
from command import *
import threading
app = Flask(__name__)

def run_main():
    main(["192.168.80.3"])
threading.Thread(target=run_main, daemon=True).start()
@app.route("/index")
def main():
    return render_template('index.html')

@app.route('/data',methods = ['POST', 'GET'])
def data():
    if request.method == 'POST':
        data = request.form
        print(data)
        if 'sit' in data:
            sit()
        elif 'lay' in data or 'down' in data:
            lay_down()
        elif 'stand' in data:
            stand_up()
        elif 'twerk' in data:
            twerk()
        elif "swing" in data:
            swing_tail()
        elif "bark" in data:
            bark()
        elif "fun" in data:
            fun()
        elif 'rotate_left' in data:
            rotate(0.8)
        elif 'rotate_right' in data:
            rotate(-0.8)
        elif 'walk_forward' in data:
            walk('forward')
        elif 'walk_backwards' in data:
            walk('backwards')
        elif 'walk_right' in data:
            walk('right')
        elif 'walk_left' in data:
            walk('left')
        print(str(data))
        return redirect(url_for('main'))
    else:
        print("tf my man")

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=4444, debug = True)