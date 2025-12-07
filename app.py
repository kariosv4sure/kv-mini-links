import os, json, random, string, datetime
from flask import Flask, render_template, request, redirect, jsonify, session

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Admin password from environment variable
ADMIN_PASSWORD = os.environ.get('KV_ADMIN_PASSWORD', 'admin123')

# Load or initialize links DB
try:
    with open('links.json', 'r') as f:
        links = json.load(f)
except:
    links = {}

# ------------------------------ #
#   Short Code Generator
# ------------------------------ #
def generate_short_code(length=7):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


# ------------------------------ #
#   Index (UI)
# ------------------------------ #
@app.route('/')
def index():
    return render_template('index.html')


# ------------------------------ #
#   Shorten URL
# ------------------------------ #
@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.get_json()
    long_url = data.get('long_url')
    custom_code = data.get('custom_code', '').strip()

    if not long_url:
        return jsonify({'error': 'No URL provided'}), 400

    # Custom code chosen
    if custom_code:
        if custom_code in links:
            return jsonify({'error': 'Custom code already exists'}), 400
        code = custom_code
    else:
        # Generate random short code
        code = generate_short_code()
        while code in links:
            code = generate_short_code()

    # Save link in DB
    links[code] = {
        "long_url": long_url,
        "clicks": 0,
        "created_at": str(datetime.datetime.now()),
        "last_access": None,
        "visitor_ip": None,
        "click_history": []
    }

    with open('links.json', 'w') as f:
        json.dump(links, f, indent=4)

    short_url = request.host_url + code
    return jsonify({'short_url': short_url})


# ------------------------------ #
#   Redirect Handler
# ------------------------------ #
@app.route('/<code>')
def redirect_to_long(code):
    link = links.get(code)

    if not link:
        return "Link not found", 404

    visitor_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Log click info
    link['clicks'] += 1
    link['last_access'] = timestamp
    link['visitor_ip'] = visitor_ip
    link['click_history'].append({
        "timestamp": timestamp,
        "ip": visitor_ip
    })

    with open('links.json', 'w') as f:
        json.dump(links, f, indent=4)

    return redirect(link["long_url"])


# ------------------------------ #
#   Admin Panel
# ------------------------------ #
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # Login
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect('/admin')
        return "Wrong password 💀", 403

    # If not logged in → show login page
    if not session.get('admin_logged_in'):
        return render_template('admin.html', show_login=True)

    # Dashboard stats
    total_links = len(links)
    total_clicks = sum(link['clicks'] for link in links.values())
    unique_ips = len({entry.get('ip') for link in links.values() for entry in link['click_history']})

    # Convert dict → sorted list by date
    formatted_links = []
    for code, data in links.items():
        formatted_links.append({
            "short_code": code,
            "short_url": request.host_url + code,
            "original_url": data["long_url"],
            "clicks": data["clicks"],
            "last_access": data.get("last_access", "—"),
            "visitor_ip": data.get("visitor_ip", "—")
        })

    formatted_links.sort(key=lambda x: x["short_code"])

    return render_template(
        'admin.html',
        show_login=False,
        links=formatted_links,
        total_links=total_links,
        total_clicks=total_clicks,
        unique_ips=unique_ips
    )


# ------------------------------ #
#   Logout
# ------------------------------ #
@app.route('/logout', methods=['POST'])
def logout():
    session.pop('admin_logged_in', None)
    return redirect('/admin')


# ------------------------------ #
#   Run Server
# ------------------------------ #
if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
