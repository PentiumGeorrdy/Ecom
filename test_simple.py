from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "<h1 style='color: green; text-align: center; padding: 100px; background: black;'>TEST SIMPLE FLASK : ÇA MARCHE !</h1>"

@app.route('/debug-test')
def debug():
    return "<h1 style='color: red; background: yellow; padding: 50px;'>ROUTE /debug-test FONCTIONNE !</h1>"

if __name__ == '__main__':
    print("=== TEST SIMPLE FLASK ===")
    print("Ouvre ton navigateur et va sur : http://127.0.0.1:5000")
    print("ou http://127.0.0.1:5000/debug-test")
    app.run(host='127.0.0.1', port=5001, debug=True)