import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import * as Speech from 'expo-speech';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function ContentIdeas() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  const contentType = params.contentType as string;
  
  const [topic, setTopic] = useState('');
  const [ideas, setIdeas] = useState('');
  const [loading, setLoading] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  const generateIdeas = async () => {
    if (!topic.trim()) {
      Alert.alert('Error', 'Please enter a topic');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/api/generate-ideas`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          topic: topic,
          platform: platform,
          language: language,
          content_type: contentType,
        }),
      });

      const data = await response.json();
      setIdeas(data.ideas);
      
      // Auto-save to history
      await saveToHistory(data.ideas);
    } catch (error) {
      Alert.alert('Error', 'Failed to generate ideas. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const saveToHistory = async (content: string) => {
    try {
      const history = await AsyncStorage.getItem('contentHistory');
      const items = history ? JSON.parse(history) : [];
      items.unshift({
        id: Date.now().toString(),
        type: 'Content Ideas',
        topic: topic,
        content: content,
        platform: platform,
        language: language,
        contentType: contentType,
        date: new Date().toISOString(),
      });
      // Keep last 50 items
      if (items.length > 50) items.pop();
      await AsyncStorage.setItem('contentHistory', JSON.stringify(items));
    } catch (error) {
      console.log('Failed to save to history:', error);
    }
  };

  const copyToClipboard = async () => {
    if (ideas) {
      await Clipboard.setStringAsync(ideas);
      Alert.alert('Copied!', 'Content copied to clipboard');
    }
  };

  const speakText = async () => {
    if (ideas) {
      if (speaking) {
        Speech.stop();
        setSpeaking(false);
      } else {
        setSpeaking(true);
        // Determine language code for TTS
        const languageCode = getLanguageCode(language);
        Speech.speak(ideas, {
          language: languageCode,
          onDone: () => setSpeaking(false),
          onStopped: () => setSpeaking(false),
          onError: () => {
            setSpeaking(false);
            Alert.alert('Error', 'Text-to-speech failed');
          },
        });
      }
    }
  };

  const getLanguageCode = (lang: string) => {
    const codes: { [key: string]: string } = {
      'English': 'en-US',
      'Hindi': 'hi-IN',
      'Hinglish': 'en-IN',
      'Marathi': 'mr-IN',
      'Telugu': 'te-IN',
    };
    return codes[lang] || 'en-US';
  };

  const saveContent = async () => {
    if (ideas) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Content Ideas',
          topic: topic,
          content: ideas,
          platform: platform,
          language: language,
          contentType: contentType,
          date: new Date().toISOString(),
        });
        await AsyncStorage.setItem('savedContent', JSON.stringify(items));
        Alert.alert('Saved!', 'Content saved locally');
      } catch (error) {
        Alert.alert('Error', 'Failed to save content');
      }
    }
  };

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        <View style={styles.infoCard}>
          <Text style={styles.infoText}>
            {platform}{contentType ? ` • ${contentType}` : ''} • {language}
          </Text>
        </View>

        <View style={styles.inputContainer}>
          <TextInput
            style={styles.input}
            placeholder="Enter your topic..."
            placeholderTextColor="#666"
            value={topic}
            onChangeText={setTopic}
            multiline
          />
        </View>

        <TouchableOpacity
          style={[styles.generateButton, loading && styles.buttonDisabled]}
          onPress={generateIdeas}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Generate Ideas</Text>
          )}
        </TouchableOpacity>

        {ideas ? (
          <View style={styles.resultContainer}>
            <View style={styles.resultHeader}>
              <Text style={styles.resultTitle}>Your Content Ideas</Text>
              <View style={styles.actionButtons}>
                <TouchableOpacity style={styles.iconButton} onPress={speakText}>
                  <Ionicons 
                    name={speaking ? "stop-circle-outline" : "volume-high-outline"} 
                    size={24} 
                    color="#4ECDC4" 
                  />
                </TouchableOpacity>
                <TouchableOpacity style={styles.iconButton} onPress={copyToClipboard}>
                  <Ionicons name="copy-outline" size={24} color="#4ECDC4" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.iconButton} onPress={saveContent}>
                  <Ionicons name="bookmark-outline" size={24} color="#4ECDC4" />
                </TouchableOpacity>
              </View>
            </View>
            <View style={styles.resultContent}>
              <Text style={styles.resultText}>{ideas}</Text>
            </View>
          </View>
        ) : null}

        <View style={styles.bottomPadding} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0a0a',
  },
  scrollView: {
    flex: 1,
  },
  infoCard: {
    margin: 16,
    padding: 12,
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  infoText: {
    color: '#4ECDC4',
    fontSize: 14,
    fontWeight: '600',
    textAlign: 'center',
  },
  inputContainer: {
    margin: 16,
    marginTop: 8,
  },
  input: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
    minHeight: 100,
    textAlignVertical: 'top',
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  generateButton: {
    margin: 16,
    marginTop: 8,
    backgroundColor: '#4ECDC4',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#0a0a0a',
    fontSize: 16,
    fontWeight: 'bold',
  },
  resultContainer: {
    margin: 16,
    marginTop: 8,
  },
  resultHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  resultTitle: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  iconButton: {
    padding: 8,
  },
  resultContent: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  resultText: {
    color: '#ddd',
    fontSize: 15,
    lineHeight: 24,
  },
  bottomPadding: {
    height: 40,
  },
});