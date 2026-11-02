from flask import Flask #flask library is used for creating web applications in Python.
app = Flask(__name__) #This creates your web application and stores it in a variable called app. __name__ is a built-in Python variable holding the name of the current file/module.

@app.route("/") #When this url is visited, it runs the below function. This will run in http://localhost:8000/
def hello():
    return "Hello from Compose!" #You can go to http://localhost:8000 in your browser and you will see this message.

if __name__ == "__main__": #This block of code only runs if the script is executed directly (not imported as a module).
    app.run(host="0.0.0.0", port=8000, debug=True) #sets the container to listen to all network interfaces. We will want to change debug to = False later.
