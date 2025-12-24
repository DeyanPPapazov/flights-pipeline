from flask import Flask, request, render_template
import pandas as pd
import os 

app = Flask(__name__)
UPLOAD_FOLDER = 'data/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER