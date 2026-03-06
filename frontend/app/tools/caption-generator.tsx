import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function CaptionGenerator() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  
  const [topic, setTopic] = useState('');
  const [caption, setCaption] = useState('');
  const [loading, setLoading] = useState(false);

  const generateCaption = async () => {
    if (!topic.trim()) {
      Alert.alert('Error', 'Please enter a topic');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/api/generate-caption`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          topic: topic,
          platform: platform,
          language: language,
        }),
      });

      const data = await response.json();
      setCaption(data.caption);
    } catch (error) {
      Alert.alert('Error', 'Failed to generate caption. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = async () => {
    if (caption) {
      await Clipboard.setStringAsync(caption);
      Alert.alert('Copied!', 'Caption copied to clipboard');
    }
  };

  const saveContent = async () => {
    if (caption) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Caption',
          topic: topic,
          content: caption,
          platform: platform,
          language: language,
          date: new Date().toISOString(),
        });
        await AsyncStorage.setItem('savedContent', JSON.stringify(items));
        Alert.alert('Saved!', 'Caption saved locally');
      } catch (error) {
        Alert.alert('Error', 'Failed to save caption');
      }
    }
  };

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        <View style={styles.infoCard}>
          <Text style={styles.infoText}>
            {platform} • {language}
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
          onPress={generateCaption}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Generate Caption</Text>
          )}
        </TouchableOpacity>

        {caption ? (
          <View style={styles.resultContainer}>
            <View style={styles.resultHeader}>
              <Text style={styles.resultTitle}>Your Caption</Text>
              <View style={styles.actionButtons}>
                <TouchableOpacity style={styles.iconButton} onPress={copyToClipboard}>
                  <Ionicons name="copy-outline" size={24} color="#95E1D3" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.iconButton} onPress={saveContent}>
                  <Ionicons name="bookmark-outline" size={24} color="#95E1D3" />
                </TouchableOpacity>
              </View>
            </View>
            <View style={styles.resultContent}>
              <Text style={styles.resultText}>{caption}</Text>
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
    color: '#95E1D3',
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
    backgroundColor: '#95E1D3',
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