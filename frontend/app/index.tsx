import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, StatusBar } from 'react-native';
import { useRouter } from 'expo-router';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';

const PLATFORMS = ['Instagram', 'YouTube', 'Facebook', 'TikTok'];
const LANGUAGES = ['English', 'Hindi', 'Hinglish', 'Marathi', 'Telugu'];
const CONTENT_TYPES = ['Shorts', 'Long Video'];
const NICHES = ['Comedy', 'Gaming', 'Motivation', 'Education', 'Vlog', 'Technology', 'Lifestyle', 'Fitness', 'Food', 'Travel'];

const TOOLS = [
  { id: 1, name: 'Content Ideas', icon: 'bulb', route: '/tools/content-ideas', color: '#FF6B6B' },
  { id: 2, name: 'Script Generator', icon: 'document-text', route: '/tools/script-generator', color: '#4ECDC4' },
  { id: 3, name: 'Caption + Hashtags', icon: 'pricetag', route: '/tools/caption-generator', color: '#95E1D3' },
  { id: 4, name: 'Thumbnail Ideas', icon: 'image', route: '/tools/thumbnail-generator', color: '#FFD93D' },
  { id: 5, name: 'Viral Hooks', icon: 'fish', route: '/tools/hook-generator', color: '#F38181' },
  { id: 6, name: 'Trending Topics', icon: 'trending-up', route: '/tools/trending-topics', color: '#AA96DA' },
  { id: 7, name: 'Content Planner', icon: 'calendar', route: '/tools/content-planner', color: '#6BCB77' },
];

export default function Index() {
  const router = useRouter();
  const [selectedPlatform, setSelectedPlatform] = useState('Instagram');
  const [selectedLanguage, setSelectedLanguage] = useState('English');
  const [selectedContentType, setSelectedContentType] = useState('Shorts');
  const [selectedNiche, setSelectedNiche] = useState('Motivation');

  useEffect(() => {
    loadPreferences();
  }, []);

  const loadPreferences = async () => {
    try {
      const platform = await AsyncStorage.getItem('selectedPlatform');
      const language = await AsyncStorage.getItem('selectedLanguage');
      const contentType = await AsyncStorage.getItem('selectedContentType');
      const niche = await AsyncStorage.getItem('selectedNiche');
      if (platform) setSelectedPlatform(platform);
      if (language) setSelectedLanguage(language);
      if (contentType) setSelectedContentType(contentType);
      if (niche) setSelectedNiche(niche);
    } catch (error) {
      console.log('Error loading preferences:', error);
    }
  };

  const handlePlatformChange = async (platform: string) => {
    setSelectedPlatform(platform);
    try {
      await AsyncStorage.setItem('selectedPlatform', platform);
    } catch (error) {
      console.log('Error saving platform:', error);
    }
  };

  const handleLanguageChange = async (language: string) => {
    setSelectedLanguage(language);
    try {
      await AsyncStorage.setItem('selectedLanguage', language);
    } catch (error) {
      console.log('Error saving language:', error);
    }
  };

  const handleContentTypeChange = async (contentType: string) => {
    setSelectedContentType(contentType);
    try {
      await AsyncStorage.setItem('selectedContentType', contentType);
    } catch (error) {
      console.log('Error saving content type:', error);
    }
  };

  const handleNicheChange = async (niche: string) => {
    setSelectedNiche(niche);
    try {
      await AsyncStorage.setItem('selectedNiche', niche);
    } catch (error) {
      console.log('Error saving niche:', error);
    }
  };

  const navigateToTool = (route: string) => {
    router.push({
      pathname: route,
      params: { 
        platform: selectedPlatform, 
        language: selectedLanguage,
        contentType: selectedPlatform === 'YouTube' ? selectedContentType : undefined,
        niche: selectedNiche
      }
    });
  };

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" />
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {/* Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.title}>Turbo Creator AI</Text>
            <Text style={styles.subtitle}>Your AI Content Assistant</Text>
          </View>
          <TouchableOpacity 
            style={styles.historyButton}
            onPress={() => router.push('/history')}
          >
            <Ionicons name="time-outline" size={28} color="#4ECDC4" />
          </TouchableOpacity>
        </View>

        {/* Platform Selector */}
        <View style={styles.selectorContainer}>
          <Text style={styles.selectorLabel}>Platform</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll}>
            {PLATFORMS.map((platform) => (
              <TouchableOpacity
                key={platform}
                style={[
                  styles.chip,
                  selectedPlatform === platform && styles.chipSelected,
                ]}
                onPress={() => handlePlatformChange(platform)}
              >
                <Text
                  style={[
                    styles.chipText,
                    selectedPlatform === platform && styles.chipTextSelected,
                  ]}
                >
                  {platform}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
        </View>

        {/* Language Selector */}
        <View style={styles.selectorContainer}>
          <Text style={styles.selectorLabel}>Language</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll}>
            {LANGUAGES.map((language) => (
              <TouchableOpacity
                key={language}
                style={[
                  styles.chip,
                  selectedLanguage === language && styles.chipSelected,
                ]}
                onPress={() => handleLanguageChange(language)}
              >
                <Text
                  style={[
                    styles.chipText,
                    selectedLanguage === language && styles.chipTextSelected,
                  ]}
                >
                  {language}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
        </View>

        {/* YouTube Content Type Selector - Only show when YouTube is selected */}
        {selectedPlatform === 'YouTube' && (
          <View style={styles.selectorContainer}>
            <Text style={styles.selectorLabel}>Content Type</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll}>
              {CONTENT_TYPES.map((contentType) => (
                <TouchableOpacity
                  key={contentType}
                  style={[
                    styles.chip,
                    selectedContentType === contentType && styles.chipSelectedYT,
                  ]}
                  onPress={() => handleContentTypeChange(contentType)}
                >
                  <Text
                    style={[
                      styles.chipText,
                      selectedContentType === contentType && styles.chipTextSelected,
                    ]}
                  >
                    {contentType}
                  </Text>
                </TouchableOpacity>
              ))}
            </ScrollView>
          </View>
        )}

        {/* Tools Grid */}
        <View style={styles.gridContainer}>
          <Text style={styles.sectionTitle}>Choose Your Tool</Text>
          <View style={styles.grid}>
            {TOOLS.map((tool) => (
              <TouchableOpacity
                key={tool.id}
                style={[styles.toolCard, { borderColor: tool.color }]}
                onPress={() => navigateToTool(tool.route)}
                activeOpacity={0.7}
              >
                <View style={[styles.iconContainer, { backgroundColor: tool.color }]}>
                  <Ionicons name={tool.icon as any} size={32} color="#fff" />
                </View>
                <Text style={styles.toolName}>{tool.name}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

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
  header: {
    paddingTop: 60,
    paddingHorizontal: 24,
    paddingBottom: 24,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  historyButton: {
    padding: 8,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#888',
  },
  selectorContainer: {
    paddingHorizontal: 24,
    marginBottom: 20,
  },
  selectorLabel: {
    fontSize: 14,
    color: '#aaa',
    marginBottom: 12,
    fontWeight: '600',
  },
  chipScroll: {
    flexDirection: 'row',
  },
  chip: {
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 20,
    backgroundColor: '#1a1a1a',
    marginRight: 12,
    borderWidth: 1,
    borderColor: '#2a2a2a',
  },
  chipSelected: {
    backgroundColor: '#4ECDC4',
    borderColor: '#4ECDC4',
  },
  chipSelectedYT: {
    backgroundColor: '#FF6B6B',
    borderColor: '#FF6B6B',
  },
  chipText: {
    color: '#888',
    fontSize: 14,
    fontWeight: '600',
  },
  chipTextSelected: {
    color: '#0a0a0a',
  },
  gridContainer: {
    paddingHorizontal: 24,
    marginTop: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 20,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  toolCard: {
    width: '48%',
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    alignItems: 'center',
    borderWidth: 2,
  },
  iconContainer: {
    width: 64,
    height: 64,
    borderRadius: 32,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 12,
  },
  toolName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#fff',
    textAlign: 'center',
  },
  bottomPadding: {
    height: 40,
  },
});