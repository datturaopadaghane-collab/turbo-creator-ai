import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import * as Speech from 'expo-speech';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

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

export default function ScriptGenerator() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  const contentType = params.contentType as string;
  
  const [idea, setIdea] = useState('');
  const [script, setScript] = useState('');
  const [loading, setLoading] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  const generateScript = async () => {
    if (!idea.trim()) {
      Alert.alert('Error', 'Please enter an idea or topic');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/api/generate-script`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: idea,
          platform: platform,
          language: language,
          content_type: contentType,
        }),
      });

      const data = await response.json();
      setScript(data.script);
    } catch (error) {
      Alert.alert('Error', 'Failed to generate script. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = async () => {
    if (script) {
      await Clipboard.setStringAsync(script);
      Alert.alert('Copied!', 'Script copied to clipboard');
    }
  };

  const speakText = async () => {
    if (script) {
      if (speaking) {
        Speech.stop();
        setSpeaking(false);
      } else {
        setSpeaking(true);
        Speech.speak(script, {
          language: getLanguageCode(language),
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

  const saveContent = async () => {
    if (script) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Script',
          topic: idea,
          content: script,
          platform: platform,
          language: language,
          contentType: contentType,
          date: new Date().toISOString(),
        });
        await AsyncStorage.setItem('savedContent', JSON.stringify(items));
        Alert.alert('Saved!', 'Script saved locally');
      } catch (error) {
        Alert.alert('Error', 'Failed to save script');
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
            placeholder="Enter your idea or topic..."
            placeholderTextColor="#666"
            value={idea}
            onChangeText={setIdea}
            multiline
          />
        </View>

        <TouchableOpacity
          style={[styles.generateButton, loading && styles.buttonDisabled]}
          onPress={generateScript}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Generate Script</Text>
          )}
        </TouchableOpacity>

        {script ? (
          <View style={styles.resultContainer}>
            <View style={styles.resultHeader}>
              <Text style={styles.resultTitle}>Your Script</Text>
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
              <Text style={styles.resultText}>{script}</Text>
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