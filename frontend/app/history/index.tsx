import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import * as Speech from 'expo-speech';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface HistoryItem {
  id: string;
  type: string;
  topic: string;
  content: string;
  platform: string;
  language: string;
  contentType?: string;
  date: string;
}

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

export default function History() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [speakingId, setSpeakingId] = useState<string | null>(null);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const data = await AsyncStorage.getItem('contentHistory');
      if (data) {
        setHistory(JSON.parse(data));
      }
    } catch (error) {
      console.log('Error loading history:', error);
    }
  };

  const clearHistory = () => {
    Alert.alert(
      'Clear History',
      'Are you sure you want to delete all history?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Clear',
          style: 'destructive',
          onPress: async () => {
            await AsyncStorage.removeItem('contentHistory');
            setHistory([]);
            Alert.alert('Cleared!', 'History has been cleared');
          },
        },
      ]
    );
  };

  const deleteItem = (id: string) => {
    Alert.alert(
      'Delete Item',
      'Are you sure you want to delete this item?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            const newHistory = history.filter(item => item.id !== id);
            setHistory(newHistory);
            await AsyncStorage.setItem('contentHistory', JSON.stringify(newHistory));
            Alert.alert('Deleted!', 'Item has been removed');
          },
        },
      ]
    );
  };

  const copyToClipboard = async (content: string) => {
    await Clipboard.setStringAsync(content);
    Alert.alert('Copied!', 'Content copied to clipboard');
  };

  const speakText = (item: HistoryItem) => {
    if (speakingId === item.id) {
      Speech.stop();
      setSpeakingId(null);
    } else {
      setSpeakingId(item.id);
      Speech.speak(item.content, {
        language: getLanguageCode(item.language),
        onDone: () => setSpeakingId(null),
        onStopped: () => setSpeakingId(null),
        onError: () => {
          setSpeakingId(null);
          Alert.alert('Error', 'Text-to-speech failed');
        },
      });
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getTypeColor = (type: string) => {
    const colors: { [key: string]: string } = {
      'Content Ideas': '#FF6B6B',
      'Script': '#4ECDC4',
      'Caption + Hashtags': '#95E1D3',
      'Thumbnail': '#FFD93D',
      'Viral Hooks': '#F38181',
      'Trending Topics': '#AA96DA',
      'Content Plan': '#6BCB77',
    };
    return colors[type] || '#4ECDC4';
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>History</Text>
        {history.length > 0 && (
          <TouchableOpacity onPress={clearHistory} style={styles.clearButton}>
            <Ionicons name="trash-outline" size={20} color="#FF6B6B" />
            <Text style={styles.clearText}>Clear</Text>
          </TouchableOpacity>
        )}
      </View>

      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {history.length === 0 ? (
          <View style={styles.emptyContainer}>
            <Ionicons name="time-outline" size={64} color="#444" />
            <Text style={styles.emptyText}>No history yet</Text>
            <Text style={styles.emptySubtext}>
              Your generated content will appear here
            </Text>
          </View>
        ) : (
          history.map((item) => (
            <View key={item.id} style={styles.historyItem}>
              <View style={styles.itemHeader}>
                <View style={styles.itemHeaderLeft}>
                  <View style={[styles.typeBadge, { backgroundColor: getTypeColor(item.type) }]}>
                    <Text style={styles.typeBadgeText}>{item.type}</Text>
                  </View>
                  <Text style={styles.dateText}>{formatDate(item.date)}</Text>
                </View>
                <TouchableOpacity onPress={() => deleteItem(item.id)}>
                  <Ionicons name="close-circle-outline" size={24} color="#666" />
                </TouchableOpacity>
              </View>

              <Text style={styles.topicText}>{item.topic}</Text>
              
              <View style={styles.metaInfo}>
                <Text style={styles.metaText}>
                  {item.platform}{item.contentType ? ` • ${item.contentType}` : ''} • {item.language}
                </Text>
              </View>

              <TouchableOpacity
                onPress={() => setExpandedId(expandedId === item.id ? null : item.id)}
                style={styles.expandButton}
              >
                <Text style={styles.expandButtonText}>
                  {expandedId === item.id ? 'Hide Content' : 'Show Content'}
                </Text>
                <Ionicons
                  name={expandedId === item.id ? 'chevron-up' : 'chevron-down'}
                  size={16}
                  color="#4ECDC4"
                />
              </TouchableOpacity>

              {expandedId === item.id && (
                <View style={styles.contentContainer}>
                  <Text style={styles.contentText}>{item.content}</Text>
                  <View style={styles.actionButtons}>
                    <TouchableOpacity
                      style={styles.actionButton}
                      onPress={() => speakText(item)}
                    >
                      <Ionicons
                        name={speakingId === item.id ? "stop-circle-outline" : "volume-high-outline"}
                        size={20}
                        color="#4ECDC4"
                      />
                    </TouchableOpacity>
                    <TouchableOpacity
                      style={styles.actionButton}
                      onPress={() => copyToClipboard(item.content)}
                    >
                      <Ionicons name="copy-outline" size={20} color="#4ECDC4" />
                    </TouchableOpacity>
                  </View>
                </View>
              )}
            </View>
          ))
        )}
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
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 60,
    paddingHorizontal: 24,
    paddingBottom: 20,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#fff',
  },
  clearButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  clearText: {
    color: '#FF6B6B',
    fontSize: 14,
    fontWeight: '600',
  },
  scrollView: {
    flex: 1,
  },
  emptyContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 100,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#666',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#444',
    marginTop: 8,
  },
  historyItem: {
    backgroundColor: '#1a1a1a',
    marginHorizontal: 16,
    marginBottom: 12,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  itemHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  itemHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    flex: 1,
  },
  typeBadge: {
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
  },
  typeBadgeText: {
    color: '#0a0a0a',
    fontSize: 12,
    fontWeight: 'bold',
  },
  dateText: {
    color: '#666',
    fontSize: 12,
  },
  topicText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 8,
  },
  metaInfo: {
    marginBottom: 12,
  },
  metaText: {
    color: '#888',
    fontSize: 13,
  },
  expandButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
    paddingVertical: 8,
  },
  expandButtonText: {
    color: '#4ECDC4',
    fontSize: 14,
    fontWeight: '600',
  },
  contentContainer: {
    marginTop: 12,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#2a2a2a',
  },
  contentText: {
    color: '#ddd',
    fontSize: 14,
    lineHeight: 22,
    marginBottom: 12,
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 12,
    justifyContent: 'flex-end',
  },
  actionButton: {
    padding: 8,
  },
  bottomPadding: {
    height: 40,
  },
});
