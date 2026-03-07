import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, ActivityIndicator, Image } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';
import * as Speech from 'expo-speech';
import * as ImagePicker from 'expo-image-picker';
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

export default function ContentIdeas() {
  const params = useLocalSearchParams();
  const platform = params.platform as string || 'Instagram';
  const language = params.language as string || 'English';
  const contentType = params.contentType as string;
  
  const [topic, setTopic] = useState('');
  const [ideas, setIdeas] = useState('');
  const [loading, setLoading] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [uploadedMedia, setUploadedMedia] = useState<string | null>(null);
  const [mediaType, setMediaType] = useState<'image' | 'video' | null>(null);
  const [useMediaMode, setUseMediaMode] = useState(false);

  useEffect(() => {
    loadUploadedMedia();
  }, []);

  const loadUploadedMedia = async () => {
    try {
      const media = await AsyncStorage.getItem('uploadedMedia');
      const type = await AsyncStorage.getItem('mediaType');
      if (media) {
        setUploadedMedia(media);
        setMediaType(type as 'image' | 'video');
      }
    } catch (error) {
      console.log('Error loading media:', error);
    }
  };

  const pickMedia = async () => {
    try {
      // Request permissions
      const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('Permission Required', 'Please allow access to your photos to upload media');
        return;
      }

      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.All,
        allowsEditing: true,
        quality: 0.7,
        base64: true,
      });

      if (!result.canceled && result.assets[0]) {
        const asset = result.assets[0];
        const base64Data = asset.base64;
        const mimeType = asset.type === 'video' ? 'video/mp4' : 'image/jpeg';
        const dataUrl = `data:${mimeType};base64,${base64Data}`;
        
        setUploadedMedia(asset.uri); // For preview
        setMediaType(asset.type as 'image' | 'video');
        
        // Save to AsyncStorage
        await AsyncStorage.setItem('uploadedMedia', asset.uri);
        await AsyncStorage.setItem('uploadedMediaBase64', dataUrl);
        await AsyncStorage.setItem('mediaType', asset.type || 'image');
        
        Alert.alert('Success!', 'Media uploaded. Now generate content based on this media.');
        setUseMediaMode(true);
      }
    } catch (error) {
      console.error('Error picking media:', error);
      Alert.alert('Error', 'Failed to upload media');
    }
  };

  const removeMedia = async () => {
    try {
      await AsyncStorage.removeItem('uploadedMedia');
      await AsyncStorage.removeItem('uploadedMediaBase64');
      await AsyncStorage.removeItem('mediaType');
      setUploadedMedia(null);
      setMediaType(null);
      setUseMediaMode(false);
      Alert.alert('Removed', 'Media has been removed');
    } catch (error) {
      console.log('Error removing media:', error);
    }
  };

  const generateIdeas = async () => {
    if (!useMediaMode && !topic.trim()) {
      Alert.alert('Error', 'Please enter a topic or upload media');
      return;
    }

    setLoading(true);
    try {
      let response;
      let data;

      if (useMediaMode && uploadedMedia) {
        // Generate from uploaded media
        const mediaBase64 = await AsyncStorage.getItem('uploadedMediaBase64');
        
        response = await fetch(`${BACKEND_URL}/api/analyze-media`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            image_data: mediaBase64,
            platform: platform,
            language: language,
            content_type: contentType,
            analysis_type: 'ideas',
          }),
        });

        data = await response.json();
        setIdeas(data.content);
        await saveToHistory(data.content, 'Generated from uploaded media');
      } else {
        // Generate from text topic
        response = await fetch(`${BACKEND_URL}/api/generate-ideas`, {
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

        data = await response.json();
        setIdeas(data.ideas);
        await saveToHistory(data.ideas, topic);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to generate ideas. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const saveToHistory = async (content: string, topicText: string) => {
    try {
      const history = await AsyncStorage.getItem('contentHistory');
      const items = history ? JSON.parse(history) : [];
      items.unshift({
        id: Date.now().toString(),
        type: 'Content Ideas',
        topic: topicText,
        content: content,
        platform: platform,
        language: language,
        contentType: contentType,
        hasMedia: useMediaMode,
        date: new Date().toISOString(),
      });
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
        Speech.speak(ideas, {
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
    if (ideas) {
      try {
        const savedItems = await AsyncStorage.getItem('savedContent');
        const items = savedItems ? JSON.parse(savedItems) : [];
        items.push({
          id: Date.now().toString(),
          type: 'Content Ideas',
          topic: useMediaMode ? 'Generated from media' : topic,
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

        {/* Media Upload Section */}
        <View style={styles.mediaSection}>
          <View style={styles.mediaSectionHeader}>
            <Ionicons name="images-outline" size={20} color="#4ECDC4" />
            <Text style={styles.mediaSectionTitle}>Media Upload</Text>
          </View>
          
          {uploadedMedia ? (
            <View style={styles.mediaPreviewContainer}>
              <View style={styles.mediaPreview}>
                {mediaType === 'image' ? (
                  <Image source={{ uri: uploadedMedia }} style={styles.mediaImage} />
                ) : (
                  <View style={styles.videoPlaceholder}>
                    <Ionicons name="videocam" size={48} color="#666" />
                    <Text style={styles.videoText}>Video Uploaded</Text>
                  </View>
                )}
              </View>
              <View style={styles.mediaActions}>
                <TouchableOpacity style={styles.mediaActionButton} onPress={removeMedia}>
                  <Ionicons name="trash-outline" size={18} color="#FF6B6B" />
                  <Text style={styles.removeText}>Remove</Text>
                </TouchableOpacity>
                <TouchableOpacity 
                  style={[styles.mediaActionButton, styles.useMediaButton]} 
                  onPress={() => setUseMediaMode(!useMediaMode)}
                >
                  <Ionicons 
                    name={useMediaMode ? "checkmark-circle" : "ellipse-outline"} 
                    size={18} 
                    color="#4ECDC4" 
                  />
                  <Text style={styles.useMediaText}>
                    {useMediaMode ? 'Using Media' : 'Use Media'}
                  </Text>
                </TouchableOpacity>
              </View>
            </View>
          ) : (
            <TouchableOpacity style={styles.uploadButton} onPress={pickMedia}>
              <Ionicons name="cloud-upload-outline" size={32} color="#4ECDC4" />
              <Text style={styles.uploadButtonText}>Upload Image or Video</Text>
              <Text style={styles.uploadSubtext}>AI will analyze and generate ideas</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Text Input Section */}
        {!useMediaMode && (
          <View style={styles.inputContainer}>
            <Text style={styles.inputLabel}>Or Enter Topic</Text>
            <TextInput
              style={styles.input}
              placeholder="Enter your topic..."
              placeholderTextColor="#666"
              value={topic}
              onChangeText={setTopic}
              multiline
            />
          </View>
        )}

        <TouchableOpacity
          style={[styles.generateButton, loading && styles.buttonDisabled]}
          onPress={generateIdeas}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <>
              <Ionicons name="sparkles" size={20} color="#0a0a0a" style={{ marginRight: 8 }} />
              <Text style={styles.buttonText}>
                {useMediaMode ? 'Generate from Media' : 'Generate Ideas'}
              </Text>
            </>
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
  mediaSection: {
    margin: 16,
    marginTop: 8,
  },
  mediaSectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
    gap: 8,
  },
  mediaSectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
  },
  uploadButton: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 32,
    alignItems: 'center',
    borderWidth: 2,
    borderColor: '#4ECDC4',
    borderStyle: 'dashed',
  },
  uploadButtonText: {
    color: '#4ECDC4',
    fontSize: 16,
    fontWeight: '600',
    marginTop: 12,
  },
  uploadSubtext: {
    color: '#666',
    fontSize: 13,
    marginTop: 4,
  },
  mediaPreviewContainer: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  mediaPreview: {
    width: '100%',
    height: 200,
    borderRadius: 8,
    overflow: 'hidden',
    backgroundColor: '#0a0a0a',
  },
  mediaImage: {
    width: '100%',
    height: '100%',
    resizeMode: 'cover',
  },
  videoPlaceholder: {
    width: '100%',
    height: '100%',
    justifyContent: 'center',
    alignItems: 'center',
  },
  videoText: {
    color: '#666',
    fontSize: 14,
    marginTop: 8,
  },
  mediaActions: {
    flexDirection: 'row',
    marginTop: 12,
    gap: 12,
  },
  mediaActionButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 10,
    borderRadius: 8,
    backgroundColor: '#0a0a0a',
    gap: 6,
  },
  useMediaButton: {
    borderWidth: 1,
    borderColor: '#4ECDC4',
  },
  removeText: {
    color: '#FF6B6B',
    fontSize: 14,
    fontWeight: '600',
  },
  useMediaText: {
    color: '#4ECDC4',
    fontSize: 14,
    fontWeight: '600',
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
