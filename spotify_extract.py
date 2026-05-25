import spotipy
import json
import os
import pandas as pd
from dotenv import load_dotenv
import boto3
from datetime import datetime
load_dotenv()

def extract_spotify_data():
    client_id = os.environ.get('SPOTIPY_CLIENT_ID')
    client_secret = os.environ.get('SPOTIPY_CLIENT_SECRET')
    refresh_token = os.environ.get('SPOTIPY_REFRESH_TOKEN')
    
    playlist_link = 'https://open.spotify.com/playlist/0guFoqp22f1hzfpvPCwSg8?si=zLVHr9GHQWOM_M6GwndkwA&pi=Eq_r7d1IQ8iVm'
    playlist_uri = playlist_link.split('/')[-1].split('?')[0]
    
    auth_manager = spotipy.SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri='http://127.0.0.1:8080/callback',
        scope='playlist-read-private'
    )
    
    token_info = auth_manager.refresh_access_token(refresh_token)
    sp = spotipy.Spotify(auth=token_info['access_token'],requests_timeout=15)
    raw_data = sp.playlist_tracks(playlist_uri)
   
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.environ.get('AWS_ACCESS_KEY'),
        aws_secret_access_key=os.environ.get('AWS_SECRET_KEY'),
        region_name='us-east-1' 
    )
    

    filename = f"spotify_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    

    bucket_name = 'spotify-etl-project-skb' 
    s3_key = f"raw_data/to_processed/{filename}" 
    
    s3.put_object(
        Bucket=bucket_name, 
        Key=s3_key, 
        Body=json.dumps(raw_data)
    )
    
    print(f"Success! Uploaded {filename} to S3.")

if __name__ == '__main__':
    extract_spotify_data()