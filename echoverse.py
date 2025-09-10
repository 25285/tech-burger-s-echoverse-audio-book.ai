#!/usr/bin/env python3
"""
EchoVerse - AI Audiobook Creator (Single File Version)
A complete Flask web application for creating AI-powered audiobooks with 3D effects.
"""

from flask import Flask, render_template_string, request, jsonify
import requests
from gtts import gTTS
import io
import base64
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'echoverse-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# HTML template with embedded CSS and JavaScript
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EchoVerse - AI Audiobook Creator</title>
    <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🎙️</text></svg>">
    <style>
        :root {
            --bg-color: #030617;
            --primary-color: #38bdf8;
            --secondary-color: #e2e8f0;
            --card-bg: rgba(15, 23, 42, 0.7);
            --border-color: rgba(56, 189, 248, 0.2);
            --text-color: #94a3b8;
            --success-color: #10b981;
            --error-color: #ef4444;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: var(--bg-color);
            color: var(--secondary-color);
            cursor: none;
            overflow-x: hidden;
        }

        #bg-canvas {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            z-index: -1;
        }

        .cursor {
            position: fixed;
            width: 25px;
            height: 25px;
            border: 2px solid var(--primary-color);
            border-radius: 50%;
            left: 0;
            top: 0;
            pointer-events: none;
            transform: translate(-50%, -50%);
            transition: width 0.2s, height 0.2s, background-color 0.2s, transform 0.1s linear;
            z-index: 10001;
        }

        .cursor.hover {
            width: 50px;
            height: 50px;
            background-color: rgba(56, 189, 248, 0.2);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
            position: relative;
            z-index: 1;
        }

        .header {
            text-align: center;
            margin-bottom: 3rem;
        }

        .main-title {
            font-size: clamp(2.5rem, 8vw, 4rem);
            font-weight: 800;
            color: #fff;
            margin-bottom: 1rem;
        }

        .typed-text {
            border-right: .15em solid var(--primary-color);
            white-space: nowrap;
            overflow: hidden;
            display: inline-block;
            vertical-align: middle;
        }

        .subtitle {
            font-size: 1.2rem;
            color: var(--text-color);
            margin-bottom: 0.5rem;
        }

        .description {
            font-size: 1rem;
            color: var(--text-color);
            opacity: 0.8;
        }

        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-top: 2rem;
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 1rem;
            padding: 2rem;
            backdrop-filter: blur(10px);
        }

        .card h2 {
            color: #fff;
            margin-bottom: 1.5rem;
            font-size: 1.5rem;
        }

        .form-group {
            margin-bottom: 1.5rem;
        }

        .form-group label {
            display: block;
            margin-bottom: 0.5rem;
            color: var(--secondary-color);
            font-weight: 600;
        }

        .form-control {
            width: 100%;
            padding: 0.75rem;
            border: 1px solid var(--border-color);
            border-radius: 0.5rem;
            background: rgba(15, 23, 42, 0.8);
            color: var(--secondary-color);
            backdrop-filter: blur(10px);
            transition: border-color 0.3s, box-shadow 0.3s;
        }

        .form-control:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.1);
        }

        textarea.form-control {
            min-height: 150px;
            resize: vertical;
        }

        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
        }

        .radio-group {
            display: flex;
            gap: 1rem;
            margin-bottom: 1rem;
        }

        .radio-item {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .radio-item input[type="radio"] {
            appearance: none;
            width: 18px;
            height: 18px;
            border: 2px solid var(--border-color);
            border-radius: 50%;
            position: relative;
            cursor: pointer;
        }

        .radio-item input[type="radio"]:checked {
            border-color: var(--primary-color);
        }

        .radio-item input[type="radio"]:checked::after {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 8px;
            height: 8px;
            background: var(--primary-color);
            border-radius: 50%;
        }

        .btn {
            padding: 0.75rem 2rem;
            border: none;
            border-radius: 50px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
            text-align: center;
            font-size: 1rem;
        }

        .btn-primary {
            background: linear-gradient(45deg, var(--primary-color), #1d4ed8);
            color: var(--bg-color);
        }

        .btn-primary:hover {
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(56, 189, 248, 0.3);
        }

        .btn-success {
            background: linear-gradient(45deg, var(--success-color), #059669);
            color: white;
        }

        .btn-success:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(16, 185, 129, 0.3);
        }

        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }

        .btn-full {
            width: 100%;
        }

        .file-upload {
            position: relative;
            display: inline-block;
            cursor: pointer;
            width: 100%;
        }

        .file-upload input[type="file"] {
            position: absolute;
            opacity: 0;
            width: 100%;
            height: 100%;
            cursor: pointer;
        }

        .file-upload-label {
            display: block;
            padding: 0.75rem;
            border: 2px dashed var(--border-color);
            border-radius: 0.5rem;
            text-align: center;
            transition: border-color 0.3s;
        }

        .file-upload:hover .file-upload-label {
            border-color: var(--primary-color);
        }

        .alert {
            padding: 1rem;
            border-radius: 0.5rem;
            margin-bottom: 1rem;
        }

        .alert-error {
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #fca5a5;
        }

        .alert-success {
            background: rgba(16, 185, 129, 0.1);
            border: 1px solid rgba(16, 185, 129, 0.3);
            color: #6ee7b7;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 2rem;
        }

        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid var(--border-color);
            border-top: 4px solid var(--primary-color);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 1rem;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .result-section {
            display: none;
        }

        .audio-player {
            width: 100%;
            margin: 1rem 0;
        }

        .text-preview {
            max-height: 200px;
            overflow-y: auto;
            padding: 1rem;
            background: rgba(15, 23, 42, 0.8);
            border-radius: 0.5rem;
            border: 1px solid var(--border-color);
            margin-bottom: 1rem;
            line-height: 1.6;
        }

        .how-to-use {
            padding: 1.5rem;
        }

        .how-to-use h3 {
            color: var(--primary-color);
            margin-bottom: 1rem;
        }

        .how-to-use ol {
            color: var(--text-color);
            line-height: 1.8;
            padding-left: 1.2rem;
        }

        .how-to-use li {
            margin-bottom: 0.5rem;
        }

        .features {
            margin-top: 2rem;
        }

        .features h3 {
            color: var(--primary-color);
            margin-bottom: 1rem;
        }

        .features ul {
            list-style: none;
            padding: 0;
        }

        .features li {
            padding: 0.5rem 0;
            color: var(--text-color);
        }

        .features li::before {
            content: "✨ ";
            color: var(--primary-color);
        }

        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            
            .form-row {
                grid-template-columns: 1fr;
            }
            
            .radio-group {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <canvas id="bg-canvas"></canvas>
    <div class="cursor"></div>

    <div class="container">
        <header class="header">
            <h1 class="main-title">
                <span class="typed-text"></span>
            </h1>
            <p class="subtitle">AI Audiobook Creator</p>
            <p class="description">Bring your text to life with AI-powered narration and customizable voices</p>
        </header>

        <div class="main-content">
            <div class="card">
                <h2>📝 Create Your Audiobook</h2>
                
                <form id="audiobookForm">
                    <div class="form-group">
                        <label for="apiKey">🔑 Gemini API Key</label>
                        <input type="password" id="apiKey" class="form-control" placeholder="Enter your Google Gemini API key..." required>
                        <small style="color: var(--text-color); font-size: 0.875rem; margin-top: 0.25rem; display: block;">
                            Get your free API key from <a href="https://aistudio.google.com/" target="_blank" style="color: var(--primary-color);">Google AI Studio</a>
                        </small>
                    </div>

                    <div class="form-group">
                        <label>📄 Input Method</label>
                        <div class="radio-group">
                            <label class="radio-item">
                                <input type="radio" name="inputMethod" value="text" checked>
                                <span>Paste Text</span>
                            </label>
                            <label class="radio-item">
                                <input type="radio" name="inputMethod" value="file">
                                <span>Upload File</span>
                            </label>
                        </div>
                    </div>

                    <div class="form-group" id="textInput">
                        <label for="textContent">Your Text</label>
                        <textarea id="textContent" class="form-control" placeholder="Paste the text you want to convert to an audiobook..." required></textarea>
                    </div>

                    <div class="form-group" id="fileInput" style="display: none;">
                        <label>Upload Text File</label>
                        <div class="file-upload">
                            <input type="file" id="fileUpload" accept=".txt">
                            <label for="fileUpload" class="file-upload-label">
                                📁 Click to upload a .txt file
                            </label>
                        </div>
                    </div>

                    <div class="form-row">
                        <div class="form-group">
                            <label for="tone">🎨 Narration Tone</label>
                            <select id="tone" class="form-control">
                                <option value="Neutral">Neutral</option>
                                <option value="Suspenseful">Suspenseful</option>
                                <option value="Inspiring">Inspiring</option>
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="voice">🎙️ Voice Language</label>
                            <select id="voice" class="form-control">
                                <option value="en">English (US)</option>
                                <option value="en-uk">English (UK)</option>
                                <option value="en-au">English (Australia)</option>
                                <option value="en-in">English (India)</option>
                            </select>
                        </div>
                    </div>

                    <button type="submit" class="btn btn-primary btn-full">
                        🚀 Generate Audiobook
                    </button>
                </form>

                <div id="loading" class="loading">
                    <div class="spinner"></div>
                    <p>AI is working its magic...</p>
                </div>

                <div id="errorAlert" class="alert alert-error" style="display: none;"></div>
            </div>

            <div class="card">
                <div id="defaultContent">
                    <div class="how-to-use">
                        <h3>🎯 How to Use</h3>
                        <ol>
                            <li>Enter your Google Gemini API key</li>
                            <li>Input your text by pasting or uploading a .txt file</li>
                            <li>Choose your preferred tone and voice language</li>
                            <li>Click Generate to create your audiobook</li>
                            <li>Listen and download your AI-narrated content</li>
                        </ol>
                    </div>

                    <div class="features">
                        <h3>✨ Features</h3>
                        <ul>
                            <li>AI Text Rewriting with different tones</li>
                            <li>Multiple voice options in different accents</li>
                            <li>Easy-to-use interface with real-time preview</li>
                            <li>Instant download of MP3 audiobooks</li>
                            <li>Beautiful 3D starfield background</li>
                            <li>Custom cursor and typing animations</li>
                        </ul>
                    </div>
                </div>

                <div id="resultSection" class="result-section">
                    <h2>📖 Your Audiobook</h2>
                    
                    <div class="form-group">
                        <label>Rewritten Text</label>
                        <div id="rewrittenText" class="text-preview"></div>
                    </div>

                    <div class="form-group">
                        <label>🎧 Audio Player</label>
                        <audio id="audioPlayer" class="audio-player" controls style="display: none;">
                            Your browser does not support the audio element.
                        </audio>
                    </div>

                    <button id="downloadBtn" class="btn btn-success btn-full" style="display: none;">
                        ⬇️ Download Audiobook (MP3)
                    </button>

                    <div id="successAlert" class="alert alert-success" style="display: none;">
                        ✅ Audiobook generated successfully!
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script type="importmap">
        { "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.164.1/build/three.module.js" } }
    </script>
    
    <script type="module">
        import * as THREE from 'three';
        
        // --- 3D Background Effects ---
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.z = 5;
        
        const renderer = new THREE.WebGLRenderer({ 
            canvas: document.getElementById('bg-canvas'), 
            antialias: true, 
            alpha: true 
        });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        
        // Create starfield
        const starGeo = new THREE.BufferGeometry();
        const starPositions = [];
        for (let i = 0; i < 8000; i++) {
            starPositions.push(
                (Math.random() - 0.5) * 200,
                (Math.random() - 0.5) * 200,
                (Math.random() - 0.5) * 200
            );
        }
        starGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPositions, 3));
        
        const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ 
            color: 0xffffff, 
            size: 0.1, 
            transparent: true, 
            opacity: 0.8 
        }));
        scene.add(stars);
        
        // Shooting stars
        const shootingStarsGroup = new THREE.Group();
        scene.add(shootingStarsGroup);
        
        const shootingStarGeo = new THREE.SphereGeometry(0.08, 16, 8);
        shootingStarGeo.scale(1, 1, 15);
        const shootingStarMat = new THREE.MeshBasicMaterial({ color: 0xFFE58A });
        
        let isShooting = false;
        let scrollTimeout;
        
        window.addEventListener('scroll', () => {
            clearTimeout(scrollTimeout);
            scrollTimeout = setTimeout(() => {
                if (!isShooting) {
                    isShooting = true;
                    const starCount = Math.floor(Math.random() * 2) + 3;
                    
                    for (let i = 0; i < starCount; i++) {
                        const star = new THREE.Mesh(shootingStarGeo, shootingStarMat);
                        star.position.set(
                            (Math.random() - 0.5) * 20,
                            10 + (Math.random() - 0.5) * 4,
                            (Math.random() - 0.5) * 20
                        );
                        star.velocity = new THREE.Vector3(
                            (Math.random() - 0.5) * 4,
                            -25 - (Math.random() * 10),
                            (Math.random() - 0.5) * 4
                        );
                        star.lookAt(star.position.clone().add(star.velocity));
                        shootingStarsGroup.add(star);
                    }
                }
            }, 100);
        }, { passive: true });
        
        // Animation loop
        const clock = new THREE.Clock();
        function animate() {
            const delta = clock.getDelta();
            
            // Update shooting stars
            for (let i = shootingStarsGroup.children.length - 1; i >= 0; i--) {
                const star = shootingStarsGroup.children[i];
                star.position.add(star.velocity.clone().multiplyScalar(delta));
                if (star.position.y < -10) {
                    shootingStarsGroup.remove(star);
                }
            }
            
            if (shootingStarsGroup.children.length === 0) {
                isShooting = false;
            }
            
            // Rotate stars
            stars.rotation.y += delta * 0.01;
            
            renderer.render(scene, camera);
            requestAnimationFrame(animate);
        }
        animate();
        
        // Handle window resize
        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });
    </script>

    <script>
        // --- Custom Cursor ---
        const cursor = document.querySelector('.cursor');
        
        window.addEventListener('mousemove', e => {
            cursor.style.left = e.clientX + 'px';
            cursor.style.top = e.clientY + 'px';
        });
        
        // Hover effects
        document.body.addEventListener('mouseover', e => {
            if (e.target.closest('button, a, input, select, textarea, .file-upload')) {
                cursor.classList.add('hover');
            }
        });
        
        document.body.addEventListener('mouseout', e => {
            if (e.target.closest('button, a, input, select, textarea, .file-upload')) {
                cursor.classList.remove('hover');
            }
        });
        
        // --- Typing Effect ---
        const typedTextSpan = document.querySelector(".typed-text");
        const textArray = ["EchoVerse", "AI Audiobook Creator"];
        let textArrayIndex = 0;
        let charIndex = 0;
        
        function type() {
            if (charIndex < textArray[textArrayIndex].length) {
                typedTextSpan.textContent += textArray[textArrayIndex].charAt(charIndex);
                charIndex++;
                setTimeout(type, 100);
            } else {
                setTimeout(erase, 2000);
            }
        }
        
        function erase() {
            if (charIndex > 0) {
                typedTextSpan.textContent = textArray[textArrayIndex].substring(0, charIndex - 1);
                charIndex--;
                setTimeout(erase, 50);
            } else {
                textArrayIndex = (textArrayIndex + 1) % textArray.length;
                setTimeout(type, 500);
            }
        }
        
        // Start typing effect
        setTimeout(type, 1500);
        
        // --- Form Handling ---
        const form = document.getElementById('audiobookForm');
        const textInput = document.getElementById('textInput');
        const fileInput = document.getElementById('fileInput');
        const fileUpload = document.getElementById('fileUpload');
        const textContent = document.getElementById('textContent');
        const loading = document.getElementById('loading');
        const errorAlert = document.getElementById('errorAlert');
        const defaultContent = document.getElementById('defaultContent');
        const resultSection = document.getElementById('resultSection');
        
        // Input method toggle
        document.querySelectorAll('input[name="inputMethod"]').forEach(radio => {
            radio.addEventListener('change', function() {
                if (this.value === 'text') {
                    textInput.style.display = 'block';
                    fileInput.style.display = 'none';
                    textContent.required = true;
                } else {
                    textInput.style.display = 'none';
                    fileInput.style.display = 'block';
                    textContent.required = false;
                }
            });
        });
        
        // File upload handling
        fileUpload.addEventListener('change', async function() {
            const file = this.files[0];
            if (file && file.type === 'text/plain') {
                const formData = new FormData();
                formData.append('file', file);
                
                try {
                    const response = await fetch('/upload', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        textContent.value = result.content;
                        document.querySelector('input[value="text"]').checked = true;
                        textInput.style.display = 'block';
                        fileInput.style.display = 'none';
                        textContent.required = true;
                    } else {
                        showError(result.error);
                    }
                } catch (error) {
                    showError('Error uploading file: ' + error.message);
                }
            } else {
                showError('Please select a valid .txt file');
            }
        });
        
        // Form submission
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const apiKey = document.getElementById('apiKey').value.trim();
            const tone = document.getElementById('tone').value;
            const voice = document.getElementById('voice').value;
            const text = textContent.value.trim();
            
            if (!text) {
                showError('Please provide text to convert');
                return;
            }
            
            if (!apiKey) {
                showError('Please enter your Gemini API key');
                return;
            }
            
            // Show loading
            loading.style.display = 'block';
            errorAlert.style.display = 'none';
            resultSection.style.display = 'none';
            
            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        text: text,
                        tone: tone,
                        voice: voice,
                        api_key: apiKey
                    })
                });
                
                const result = await response.json();
                
                loading.style.display = 'none';
                
                if (result.success) {
                    showResult(result.rewritten_text, result.audio_base64);
                } else {
                    showError(result.error);
                }
                
            } catch (error) {
                loading.style.display = 'none';
                showError('Network error: ' + error.message);
            }
        });
        
        function showError(message) {
            errorAlert.textContent = message;
            errorAlert.style.display = 'block';
            resultSection.style.display = 'none';
        }
        
        function showResult(text, audioBase64) {
            // Show rewritten text
            document.getElementById('rewrittenText').textContent = text;
            
            // Setup audio player
            const audioPlayer = document.getElementById('audioPlayer');
            const audioBlob = base64ToBlob(audioBase64, 'audio/mp3');
            const audioUrl = URL.createObjectURL(audioBlob);
            
            audioPlayer.src = audioUrl;
            audioPlayer.style.display = 'block';
            
            // Setup download button
            const downloadBtn = document.getElementById('downloadBtn');
            downloadBtn.style.display = 'block';
            downloadBtn.onclick = function() {
                const a = document.createElement('a');
                a.href = audioUrl;
                a.download = 'echoverse_audiobook.mp3';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
            };
            
            // Show result section
            defaultContent.style.display = 'none';
            resultSection.style.display = 'block';
            document.getElementById('successAlert').style.display = 'block';
        }
        
        function base64ToBlob(base64, type) {
            const bytes = atob(base64);
            const array = new Uint8Array(bytes.length);
            for (let i = 0; i < bytes.length; i++) {
                array[i] = bytes.charCodeAt(i);
            }
            return new Blob([array], { type: type });
        }
    </script>
</body>
</html>'''

def rewrite_text_with_gemini(text, tone, api_key):
    """Rewrites text using the Google Gemini API."""
    if not api_key:
        return None, "Gemini API Key is missing."
    
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={api_key}"
    
    prompt_templates = {
        "Neutral": f"Rewrite the following text in a clear, objective, and neutral tone, ensuring the original meaning is perfectly preserved:\n\n---\n{text}\n---",
        "Suspenseful": f"Transform the following text into a suspenseful and thrilling narrative. Use techniques like foreshadowing, short sentences, and evocative imagery to build tension and mystery, while keeping the core events of the original text intact:\n\n---\n{text}\n---",
        "Inspiring": f"Rewrite the following text with an inspiring and motivational tone. Infuse it with uplifting language, powerful verbs, and a sense of hope and possibility, while retaining the central message of the original text:\n\n---\n{text}\n---"
    }
    
    prompt = prompt_templates.get(tone, prompt_templates["Neutral"])
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {'Content-Type': 'application/json'}
    
    try:
        response = requests.post(api_url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if "candidates" in result and len(result["candidates"]) > 0:
            candidate = result["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                rewritten_text = candidate["content"]["parts"][0].get("text", "").strip()
                if rewritten_text:
                    return rewritten_text, None
        
        return None, "API returned an empty response."
        
    except requests.exceptions.RequestException as e:
        error_msg = f"API Request Error: {str(e)}"
        try:
            if hasattr(e, 'response') and e.response is not None:
                error_details = e.response.json()
                if 'error' in error_details:
                    error_msg = f"API Error: {error_details['error'].get('message', str(e))}"
        except:
            pass
        return None, error_msg
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"

def generate_audio_gtts(text, lang_code='en'):
    """Generates an audio file from text using gTTS."""
    try:
        tts = gTTS(text=text, lang=lang_code, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        return audio_buffer.getvalue(), None
    except Exception as e:
        return None, f"Error generating audio: {str(e)}"

@app.route('/')
def index():
    """Main page route - FIXED: Using render_template_string instead of render_template"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate_audiobook():
    """Generate audiobook from text."""
    try:
        data = request.get_json()
        
        # Extract form data
        text = data.get('text', '').strip()
        tone = data.get('tone', 'Neutral')
        voice = data.get('voice', 'en')
        api_key = data.get('api_key', '').strip()
        
        # Validation
        if not api_key:
            return jsonify({'error': 'Please provide your Gemini API key'}), 400
        
        if not text:
            return jsonify({'error': 'Please provide text to convert'}), 400
        
        if len(text) < 10:
            return jsonify({'error': 'Please provide more substantial text (at least 10 characters)'}), 400
        
        # Rewrite text with Gemini
        rewritten_text, error = rewrite_text_with_gemini(text, tone, api_key)
        if error:
            return jsonify({'error': error}), 400
        
        # Generate audio
        audio_bytes, audio_error = generate_audio_gtts(rewritten_text, voice)
        if audio_error:
            return jsonify({'error': audio_error}), 400
        
        # Convert audio to base64 for JSON response
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        return jsonify({
            'success': True,
            'rewritten_text': rewritten_text,
            'audio_base64': audio_base64
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and file.filename.lower().endswith('.txt'):
            try:
                content = file.read().decode('utf-8')
                return jsonify({'success': True, 'content': content})
            except Exception as e:
                return jsonify({'error': f'Error reading file: {str(e)}'}), 400
        else:
            return jsonify({'error': 'Please upload a .txt file'}), 400
            
    except Exception as e:
        return jsonify({'error': f'Upload error: {str(e)}'}), 500

def install_requirements():
    """Install required packages if not already installed."""
    required_packages = ['flask', 'requests', 'gtts']
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            print(f"📦 Installing {package}...")
            os.system(f"pip install {package}")

def main():
    """Main function to set up and run the app."""
    print("🎙️ EchoVerse - AI Audiobook Creator")
    print("=" * 50)
    
    # Install requirements
    try:
        install_requirements()
        print("✅ All dependencies ready!")
    except Exception as e:
        print(f"⚠️  Dependency warning: {e}")
    
    print("\n📋 Instructions:")
    print("1. Get your Gemini API key from https://aistudio.google.com/")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Enter your API key and start creating audiobooks!")
    print("\n🚀 Starting EchoVerse...")
    print("📍 App will be available at: http://localhost:5000")
    print("🔧 To stop the app, press Ctrl+C")
    print("-" * 50)
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 EchoVerse stopped. Thanks for using it!")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == '__main__':
    main()
