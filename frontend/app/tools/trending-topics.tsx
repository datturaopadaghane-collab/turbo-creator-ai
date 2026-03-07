import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function TrendingTopics() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  const contentType = params.contentType as string;
  const niche = params.niche as string || 'Motivation';
  
  const [trending, setTrending] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Auto-generate on mount
    generateTrending();
  }, []);

  const generateTrending = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/api/trending-topics`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          platform: platform,
          language: language,
          content_type: contentType,
          niche: niche,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to fetch');
      }

      const data = await response.json();
      setTrending(data.trending);
    } catch (error) {
      console.error('Trending topics error:', error);
      // Set fallback trending topics
      setTrending(getFallbackTopics(platform, niche));
      Alert.alert('Notice', 'Showing popular topics for your niche');
    } finally {
      setLoading(false);
    }
  };

  const getFallbackTopics = (platform: string, niche: string) => {
    return `Popular ${niche} topics for ${platform}:

1. Behind the scenes content
2. Quick tips and tricks  
3. Day in the life videos
4. Tutorial and how-to content
5. Trending challenges
6. Q&A sessions
7. Product reviews
8. Transformation stories
9. Educational content
10. Entertainment and fun content`;
  };

  const copyToClipboard = async () => {
    if (trending) {
      await Clipboard.setStringAsync(trending);
      Alert.alert('Copied!', 'Trending topics copied to clipboard');
    }
  };

  const saveContent = async () => {
    if (trending) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Trending Topics',
          topic: 'Trending Topics',
          content: trending,
          platform: platform,
          language: language,
          date: new Date().toISOString(),
        });
        await AsyncStorage.setItem('savedContent', JSON.stringify(items));
        Alert.alert('Saved!', 'Trending topics saved locally');
      } catch (error) {
        Alert.alert('Error', 'Failed to save trending topics');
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

        <View style={styles.descriptionCard}>
          <Text style={styles.descriptionText}>
            Discover what's trending on {platform} right now!
          </Text>
        </View>

        <TouchableOpacity
          style={[styles.refreshButton, loading && styles.buttonDisabled]}
          onPress={generateTrending}
          disabled={loading}
        >
          <Ionicons name="refresh" size={20} color="#0a0a0a" style={{ marginRight: 8 }} />
          <Text style={styles.buttonText}>Refresh Topics</Text>
        </TouchableOpacity>

        {loading && !trending ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#AA96DA" />
            <Text style={styles.loadingText}>Loading trending topics...</Text>
          </View>
        ) : trending ? (
          <View style={styles.resultContainer}>
            <View style={styles.resultHeader}>
              <Text style={styles.resultTitle}>Trending on {platform}</Text>
              <View style={styles.actionButtons}>
                <TouchableOpacity style={styles.iconButton} onPress={copyToClipboard}>
                  <Ionicons name="copy-outline" size={24} color="#AA96DA" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.iconButton} onPress={saveContent}>
                  <Ionicons name="bookmark-outline" size={24} color="#AA96DA" />
                </TouchableOpacity>
              </View>
            </View>
            <View style={styles.resultContent}>
              <Text style={styles.resultText}>{trending}</Text>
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
    color: '#AA96DA',
    fontSize: 14,
    fontWeight: '600',
    textAlign: 'center',
  },
  descriptionCard: {
    margin: 16,
    marginTop: 8,
    padding: 16,
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  descriptionText: {
    color: '#aaa',
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20,
  },
  refreshButton: {
    margin: 16,
    marginTop: 8,
    backgroundColor: '#AA96DA',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    flexDirection: 'row',
    justifyContent: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#0a0a0a',
    fontSize: 16,
    fontWeight: 'bold',
  },
  loadingContainer: {
    margin: 16,
    padding: 40,
    alignItems: 'center',
  },
  loadingText: {
    color: '#aaa',
    fontSize: 14,
    marginTop: 16,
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