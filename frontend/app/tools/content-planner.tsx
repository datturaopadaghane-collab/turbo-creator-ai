import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function ContentPlanner() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  
  const [niche, setNiche] = useState('');
  const [plan, setPlan] = useState('');
  const [loading, setLoading] = useState(false);

  const generatePlan = async () => {
    if (!niche.trim()) {
      Alert.alert('Error', 'Please enter your content niche');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/api/content-planner`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          platform: platform,
          niche: niche,
          language: language,
        }),
      });

      const data = await response.json();
      setPlan(data.plan);
    } catch (error) {
      Alert.alert('Error', 'Failed to generate content plan. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = async () => {
    if (plan) {
      await Clipboard.setStringAsync(plan);
      Alert.alert('Copied!', 'Content plan copied to clipboard');
    }
  };

  const saveContent = async () => {
    if (plan) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Content Plan',
          topic: niche,
          content: plan,
          platform: platform,
          language: language,
          date: new Date().toISOString(),
        });
        await AsyncStorage.setItem('savedContent', JSON.stringify(items));
        Alert.alert('Saved!', 'Content plan saved locally');
      } catch (error) {
        Alert.alert('Error', 'Failed to save content plan');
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
            Get a complete weekly content strategy tailored to your niche!
          </Text>
        </View>

        <View style={styles.inputContainer}>
          <Text style={styles.inputLabel}>Your Content Niche</Text>
          <TextInput
            style={styles.input}
            placeholder="e.g., Fitness, Tech Reviews, Cooking..."
            placeholderTextColor="#666"
            value={niche}
            onChangeText={setNiche}
          />
        </View>

        <TouchableOpacity
          style={[styles.generateButton, loading && styles.buttonDisabled]}
          onPress={generatePlan}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Generate Weekly Plan</Text>
          )}
        </TouchableOpacity>

        {plan ? (
          <View style={styles.resultContainer}>
            <View style={styles.resultHeader}>
              <Text style={styles.resultTitle}>Your Weekly Plan</Text>
              <View style={styles.actionButtons}>
                <TouchableOpacity style={styles.iconButton} onPress={copyToClipboard}>
                  <Ionicons name="copy-outline" size={24} color="#6BCB77" />
                </TouchableOpacity>
                <TouchableOpacity style={styles.iconButton} onPress={saveContent}>
                  <Ionicons name="bookmark-outline" size={24} color="#6BCB77" />
                </TouchableOpacity>
              </View>
            </View>
            <View style={styles.resultContent}>
              <Text style={styles.resultText}>{plan}</Text>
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
    color: '#6BCB77',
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
  inputContainer: {
    margin: 16,
    marginTop: 8,
  },
  inputLabel: {
    color: '#aaa',
    fontSize: 14,
    marginBottom: 8,
    fontWeight: '600',
  },
  input: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  generateButton: {
    margin: 16,
    marginTop: 8,
    backgroundColor: '#6BCB77',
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