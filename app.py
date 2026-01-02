from flask import Flask, render_template, request
from transformers import pipeline
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

app = Flask(__name__)

# Setup Spotipy
client_id = "7f649ca868b641bf9776d5ae8c11b896"
client_secret = "5ae814a9ce3440d3af14adbd684ad683"

auth_manager = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
sp = spotipy.Spotify(auth_manager=auth_manager)

# Emotion Detection Model
classifier = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    framework="pt"   # 👈 force PyTorch backend
)


# Emotion → Keyword
emotion_to_keyword = {
    "joy": "happy upbeat",
    "sadness": "sad mellow acoustic",
    "anger": "aggressive hard rock",
    "fear": "ambient dark eerie",
    "love": "love romantic soft",
    "surprise": "unexpected eclectic",
    "neutral": "chill calm instrumental"
}

# Recommendations
recommendations = {
    "joy": {"poems": ["“A Light Exists in Spring” — Emily Dickinson", "“Ode to Joy” — Schiller"],
            "quotes": ["“Happiness depends upon ourselves.” — Aristotle", "“Joy is not in things; it is in us.” — Wagner"]},
    "sadness": {"poems": ["“Funeral Blues” — W.H. Auden", "“I measure every grief I meet” — Emily Dickinson"],
                "quotes": ["“The word 'happy' would lose meaning without sadness.” — Carl Jung", "“Tears come from the heart, not the brain.” — Da Vinci"]},
    "anger": {"poems": ["“The Lake Isle of Innisfree” — Yeats", "“Do not go gentle...” — Dylan Thomas"],
              "quotes": ["“Holding on to anger is like grasping a hot coal...” — Buddha", "“Anger is an acid...” — Twain"]},
    "fear": {"poems": ["“The Raven” — Poe", "“Stopping by Woods...” — Frost"],
             "quotes": ["“The only thing we have to fear is fear itself.” — FDR", "“Courage is triumph over fear.” — Mandela"]},
    "love": {"poems": ["“How Do I Love Thee?” — Browning", "“Sonnet 18” — Shakespeare"],
             "quotes": ["“The greatest happiness is the conviction of being loved.” — Victor Hugo", "“Love recognizes no barriers.” — Maya Angelou"]},
    "surprise": {"poems": ["“Miracles” — Whitman", "“Ozymandias” — Shelley"],
                 "quotes": ["“Life is full of surprises.” — Meddaugh", "“Change a situation by altering attitude.” — Osmond"]},
    "neutral": {"poems": ["“The Road Not Taken” — Frost", "“If” — Kipling"],
                "quotes": ["“The best way to predict the future is to create it.” — Drucker", "“The mind is everything.” — Buddha"]}
}

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        user_text = request.form["user_text"]

        # Emotion Detection
        result = classifier(user_text)
        detected_emotion = result[0]['label'].lower()

        # Spotify Search
        search_keyword = emotion_to_keyword.get(detected_emotion, "chill calm instrumental")
        results = sp.search(q=search_keyword, type='track', limit=5)

        songs = []
        for track in results['tracks']['items']:
            songs.append({
                "name": track['name'],
                "artist": track['artists'][0]['name'],
                "url": track['external_urls']['spotify']
            })

        # Poems & Quotes
        poems = recommendations.get(detected_emotion, recommendations['neutral'])['poems']
        quotes = recommendations.get(detected_emotion, recommendations['neutral'])['quotes']

        return render_template("index.html", emotion=detected_emotion.capitalize(),
                               songs=songs, poems=poems, quotes=quotes)

    return render_template("index.html", emotion=None)

if __name__ == "__main__":
    app.run(debug=True)
