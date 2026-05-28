import requests
import webbrowser

url = "https://cataas.com/cat/says/Feed me?json=true"
response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    
    cat_id = data['id']
    img_url = f"https://cataas.com/cat/{cat_id}"
    tags = ", ".join(data.get('tags', ['cute']))

    # 1. Create the HTML content
    html_content = f"""
    <html>
        <body style="text-align: center; font-family: 'Trebuchet MS', sans-serif; 
                     background: #121212; color: #e0e0e0; padding: 50px;">
            <h1 style="color: #ff9f43; text-transform: uppercase; letter-spacing: 2px;">Purr-fect Discovery</h1>
            
            <div style="display: inline-block; position: relative;">
                <img src="{img_url}" alt="Random Cat" 
                     style="max-width: 500px; border: 8px solid #333; border-radius: 10px; box-shadow: 0 20px 40px rgba(0,0,0,0.8);">
            </div>

            <div style="margin-top: 30px;">
                <p style="font-style: italic; color: #aaa;">Tags: {tags}</p>
                <div style="background: #ff9f43; color: black; display: inline-block; 
                            padding: 10px 20px; border-radius: 50px; font-weight: bold;">
                    Cat ID: {cat_id}
                </div>
            </div>
            
            <p style="margin-top: 40px; font-size: 0.8em; color: #555;">Powered by CATAAS API</p>
        </body>
    </html>
    """

    # 2. Save the file
    filename = "cat_poster.html"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(html_content)

    # 3. Open in browser
    print("🐾 Fetching a fresh feline...")
    webbrowser.open(filename)

else:
    print(f"The cats are napping. (Error: {response.status_code})")
