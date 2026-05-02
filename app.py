#!/usr/bin/env python3
"""
Second Brain - Personal AI with Web Interface
Backend API server

Usage:
    pip install flask
    python app.py

Then open http://localhost:5000 in your browser
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
import random
from datetime import datetime
from collections import defaultdict, Counter

app = Flask(__name__)

# Configuration
MEMORY_FILE = "brain_memory.json"
NOTES_FILE = "brain_notes.json"

# ============================================
# Data Models
# ============================================
class BrainMemory:
    def __init__(self):
        self.memories = []
        self.facts = []
        self.notes = []
        self.load()

    def load(self):
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'r') as f:
                data = json.load(f)
                self.memories = data.get("memories", [])
                self.facts = data.get("facts", [])
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, 'r') as f:
                self.notes = json.load(f)

    def save(self):
        with open(MEMORY_FILE, 'w') as f:
            json.dump({"memories": self.memories, "facts": self.facts}, f, indent=2)
        with open(NOTES_FILE, 'w') as f:
            json.dump(self.notes, f, indent=2)

    def add_note(self, text, note_type="thought"):
        note = {
            "id": str(len(self.notes) + 1),
            "text": text,
            "type": note_type,
            "createdAt": datetime.now().isoformat()
        }
        self.notes.append(note)

        # Also extract facts for AI memory
        facts = self.extract_facts(text)
        memory = {
            "content": text,
            "domain": self.detect_domain(text),
            "facts": [f.to_dict() for f in facts],
            "timestamp": datetime.now().isoformat()
        }
        self.memories.append(memory)
        self.facts.extend([f.to_dict() for f in facts])

        self.save()
        return note

    def extract_facts(self, text):
        facts = []
        t = text.lower()

        learning_keywords = ["learned", "discovered", "read", "studied", "found out", "understand"]
        if any(k in t for k in learning_keywords):
            facts.append(Fact("user", "learned", text[:100], self.detect_domain(text), 0.8))

        emotions = ["happy", "sad", "excited", "stressed", "anxious", "calm", 
                   "frustrated", "motivated", "tired", "energetic", "confused"]
        for emotion in emotions:
            if emotion in t:
                facts.append(Fact("user", "feels", emotion, "emotion", 0.7))

        work_keywords = ["project", "work", "job", "client", "meeting", "deadline"]
        if any(k in t for k in work_keywords):
            facts.append(Fact("user", "works_on", text[:80], "work", 0.6))

        health_keywords = ["gym", "run", "workout", "sleep", "eat", "diet", "meditation"]
        if any(k in t for k in health_keywords):
            facts.append(Fact("user", "did", text[:80], "health", 0.6))

        if not facts:
            facts.append(Fact("user", "said", text[:100], "general", 0.5))

        return facts

    def detect_domain(self, text):
        t = text.lower()
        domains = {
            "science": ["physics", "chemistry", "biology", "quantum", "neural", "brain", "cell", "atom", "universe"],
            "technology": ["code", "programming", "software", "ai", "computer", "app", "web", "python", "javascript"],
            "psychology": ["mind", "behavior", "cognitive", "mental", "therapy", "emotion", "consciousness"],
            "business": ["market", "sales", "revenue", "client", "customer", "strategy", "startup", "money"],
            "design": ["ui", "ux", "interface", "color", "typography", "layout", "visual", "aesthetic"],
            "health": ["gym", "run", "workout", "sleep", "diet", "nutrition", "meditation", "yoga"],
            "philosophy": ["meaning", "existence", "ethics", "morality", "truth", "reality"],
            "art": ["paint", "draw", "music", "creative", "design", "aesthetic", "beauty"]
        }

        for domain, keywords in domains.items():
            if any(k in t for k in keywords):
                return domain
        return "general"

    def think(self, query):
        q = query.lower()

        if "pattern" in q or "insight" in q or "what do you see" in q:
            return self.generate_pattern_insight()

        if "connect" in q or "interdisciplinary" in q or "bridge" in q:
            return self.generate_connection_insight()

        if "challenge" in q or "question" in q:
            return self.generate_challenge()

        if "summary" in q or "what do you know" in q or "about me" in q:
            return self.generate_summary()

        return self.generate_default_response()

    def generate_pattern_insight(self):
        if not self.memories:
            return "I don't have enough data about you yet. Start teaching me things and I'll find patterns!"

        domains = Counter(f.get("domain", "general") for f in self.facts)
        emotions = Counter(f.get("value", "") for f in self.facts if f.get("relation") == "feels")
        learned = sum(1 for f in self.facts if f.get("relation") == "learned")

        response = "🔍 Pattern Analysis:

"

        if domains:
            response += "Your Knowledge Domains:
"
            for domain, count in domains.most_common(5):
                response += f"  • {domain}: {count} facts
"
            response += "
"

        if emotions:
            top_emotion = emotions.most_common(1)[0]
            response += f"💭 Emotional Pattern: You've expressed '{top_emotion[0]}' {top_emotion[1]} times.

"

        if learned:
            response += f"📚 Learning Streak: {learned} new things recorded!

"

        response += f"🧠 Total memories: {len(self.memories)}
"
        response += "Keep feeding me knowledge and I'll find deeper connections."

        return response

    def generate_connection_insight(self):
        domains = defaultdict(list)
        for f in self.facts:
            domains[f.get("domain", "general")].append(f.get("value", ""))

        domain_names = list(domains.keys())
        if len(domain_names) < 2:
            return "I need more knowledge from different domains to find connections. Teach me about different subjects!"

        d1, d2 = random.sample(domain_names[:5], 2)
        v1 = random.choice(domains[d1])[:40]
        v2 = random.choice(domains[d2])[:40]

        return f"🔗 Interdisciplinary Insight:

Your knowledge of '{v1}...' (from {d1}) and '{v2}...' (from {d2}) could be connected.

💡 Consider: How might principles from {d1} inform your understanding of {d2}? This cross-pollination of ideas is where innovation happens.

The best insights live at the intersection of fields."

    def generate_challenge(self):
        if not self.memories:
            return "I need to know your ideas first before I can challenge them. Tell me what you're thinking about!"

        recent = self.memories[-1]["content"][:100]
        return f"⚡ Challenge:

You mentioned: "{recent}..."

🤔 Have you considered:
• The opposite perspective?
• What assumptions you're making?
• How someone with completely different experience would view this?
• What would make this idea fail?

The best ideas survive rigorous questioning."

    def generate_summary(self):
        if not self.memories:
            return "I'm just getting to know you. Start sharing your thoughts!"

        domains = Counter(f.get("domain", "general") for f in self.facts)
        recent_topics = [m["content"][:50] for m in self.memories[-5:]]

        response = "🧠 What I Know About You:

"
        response += f"Total interactions: {len(self.memories)}
"
        response += f"Knowledge domains: {len(domains)}

"

        if domains:
            response += "Top domains:
"
            for domain, count in domains.most_common(3):
                response += f"  • {domain}: {count} entries
"
            response += "
"

        response += "Recent topics:
"
        for topic in recent_topics:
            response += f"  • {topic}...
"

        return response

    def generate_default_response(self):
        responses = [
            "Interesting! I've stored this in your memory. Keep sharing your thoughts and I'll build connections over time.",
            "Noted. This adds to your growing knowledge graph. The more you share, the smarter insights I can generate.",
            "Fascinating perspective. I'm tracking patterns across everything you tell me. Ask me about connections anytime!",
            "Recorded! Your Second Brain is learning your thinking style. What else is on your mind?",
            "This is valuable input. I'll remember this and look for connections with your future entries.",
            "Got it. I'm building a model of your interests and thinking patterns. Keep going!"
        ]
        return random.choice(responses)

    def get_stats(self):
        domains = Counter(f.get("domain", "general") for f in self.facts)
        insights = sum(1 for n in self.notes if n.get("type") in ["idea", "decision", "insight"])
        return {
            "memories": len(self.memories),
            "facts": len(self.facts),
            "notes": len(self.notes),
            "insights": insights,
            "domains": len(domains)
        }

class Fact:
    def __init__(self, entity, relation, value, domain, confidence=0.5):
        self.entity = entity
        self.relation = relation
        self.value = value
        self.domain = domain
        self.confidence = confidence

    def to_dict(self):
        return {
            "entity": self.entity,
            "relation": self.relation,
            "value": self.value,
            "domain": self.domain,
            "confidence": self.confidence
        }

# Global brain instance
brain = BrainMemory()

# ============================================
# API Routes
# ============================================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/notes", methods=["GET"])
def get_notes():
    return jsonify(brain.notes)

@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.json
    note = brain.add_note(data.get("text", ""), data.get("type", "thought"))
    return jsonify(note)

@app.route("/api/notes/<note_id>", methods=["DELETE"])
def delete_note(note_id):
    brain.notes = [n for n in brain.notes if n["id"] != note_id]
    brain.save()
    return jsonify({"success": True})

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    message = data.get("message", "")

    # Learn from message
    facts = brain.extract_facts(message)
    memory = {
        "content": message,
        "domain": brain.detect_domain(message),
        "facts": [f.to_dict() for f in facts],
        "timestamp": datetime.now().isoformat()
    }
    brain.memories.append(memory)
    brain.facts.extend([f.to_dict() for f in facts])
    brain.save()

    # Generate response
    response = brain.think(message)

    return jsonify({
        "response": response,
        "insights": brain.get_insights()
    })

@app.route("/api/stats")
def get_stats():
    return jsonify(brain.get_stats())

@app.route("/api/export")
def export_data():
    data = {
        "export_date": datetime.now().isoformat(),
        "memories": brain.memories,
        "facts": brain.facts,
        "notes": brain.notes
    }

    filename = f"second_brain_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

    return send_file(filename, as_attachment=True)

@app.route("/api/clear", methods=["POST"])
def clear_data():
    brain.memories = []
    brain.facts = []
    brain.notes = []
    brain.save()
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    if os.path.exists(NOTES_FILE):
        os.remove(NOTES_FILE)
    return jsonify({"success": True})

def get_insights(self):
    insights = []
    domains = Counter(f.get("domain", "general") for f in self.facts)

    if len(domains) >= 2:
        top_two = domains.most_common(2)
        insights.append({
            "text": f"Bridge: {top_two[0][0]} ↔ {top_two[1][0]}",
            "genius": True
        })

    emotions = Counter(f.get("value", "") for f in self.facts if f.get("relation") == "feels")
    for emotion, count in emotions.most_common(1):
        if count >= 2:
            insights.append({
                "text": f"Pattern: '{emotion}' appears {count} times",
                "genius": False
            })

    learned = sum(1 for f in self.facts if f.get("relation") == "learned")
    if learned >= 3:
        insights.append({
            "text": f"Learning streak: {learned} new things!",
            "genius": False
        })

    return insights

# Add get_insights to BrainMemory
BrainMemory.get_insights = get_insights

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
