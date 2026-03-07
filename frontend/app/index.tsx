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
  { id: 1, name: 'Content Ideas', icon: 'bulb', route: '/tools/content-ideas', color: '#00C2C7' }, // Teal
  { id: 2, name: 'Script Generator', icon: 'document-text', route: '/tools/script-generator', color: '#3B82F6' }, // Blue
  { id: 3, name: 'Caption + Hashtags', icon: 'pricetag', route: '/tools/caption-generator', color: '#A855F7' }, // Purple
  { id: 4, name: 'Thumbnail Ideas', icon: 'image', route: '/tools/thumbnail-generator', color: '#FCD34D' }, // Yellow
  { id: 5, name: 'Viral Hooks', icon: 'fish', route: '/tools/hook-generator', color: '#EF4444' }, // Red
  { id: 6, name: 'Trending Topics', icon: 'trending-up', route: '/tools/trending-topics', color: '#8B5CF6' }, // Violet
  { id: 7, name: 'Content Planner', icon: 'calendar', route: '/tools/content-planner', color: '#10B981' }, // Green
];

export default function Index() {
  const router = useRouter();
  const [selectedPlatform, setSelectedPlatform] = useState('Instagram');
  const [selectedLanguage, setSelectedLanguage] = useState('English');
  const [selectedContentType, setSelectedContentType] = useState('Shorts');
  const [selectedNiche, setSelectedNiche] = useState('Motivation');
  const [hasSession, setHasSession] = useState(false);
  const [lastToolPath, setLastToolPath] = useState('');

  useEffect(() => {
    loadPreferences();
    checkForSession();
  }, []);

  const checkForSession = async () => {
    try {
      const session = await AsyncStorage.getItem('lastSession');
      if (session) {
        const sessionData = JSON.parse(session);
        const lastVisit = new Date(sessionData.timestamp);
        const now = new Date();
        const hoursSinceLastVisit = (now.getTime() - lastVisit.getTime()) / (1000 * 60 * 60);
        
        // If last visit was within 24 hours, offer to resume
        if (hoursSinceLastVisit < 24 && sessionData.lastTool) {
          setHasSession(true);
          setLastToolPath(sessionData.lastTool);
        }
      }
    } catch (error) {
      console.log('Error checking session:', error);
    }
  };

  const resumeSession = async () => {
    if (lastToolPath) {
      router.push(lastToolPath);
    }
  };

  const clearSession = async () => {
    await AsyncStorage.removeItem('lastSession');
    setHasSession(false);
  };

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

  const navigateToTool = async (route: string) => {
    // Save session before navigating
    try {
      const sessionData = {
        lastTool: route,
        lastPlatform: selectedPlatform,
        lastLanguage: selectedLanguage,
        lastContentType: selectedPlatform === 'YouTube' ? selectedContentType : undefined,
        lastNiche: selectedNiche,
        timestamp: new Date().toISOString(),
      };
      await AsyncStorage.setItem('lastSession', JSON.stringify(sessionData));
    } catch (error) {
      console.log('Error saving session:', error);
    }
    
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
            <Ionicons name="time-outline" size={28} color="#3B82F6" />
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

        {/* Niche Selector */}
        <View style={styles.selectorContainer}>
          <Text style={styles.selectorLabel}>Content Niche</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll}>
            {NICHES.map((niche) => (
              <TouchableOpacity
                key={niche}
                style={[
                  styles.chip,
                  selectedNiche === niche && styles.chipSelected,
                ]}
                onPress={() => handleNicheChange(niche)}
              >
                <Text
                  style={[
                    styles.chipText,
                    selectedNiche === niche && styles.chipTextSelected,
                  ]}
                >
                  {niche}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
        </View>

        {/* Resume Session Card */}
        {hasSession && (
          <View style={styles.resumeCard}>
            <View style={styles.resumeHeader}>
              <Ionicons name="time" size={24} color="#00C2C7" />
              <Text style={styles.resumeTitle}>Resume Last Session</Text>
            </View>
            <Text style={styles.resumeSubtitle}>Continue where you left off</Text>
            <View style={styles.resumeButtons}>
              <TouchableOpacity style={styles.resumeButton} onPress={resumeSession}>
                <Text style={styles.resumeButtonText}>Resume</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.clearButton} onPress={clearSession}>
                <Text style={styles.clearButtonText}>Start Fresh</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}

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
                style={styles.toolCard}
                onPress={() => navigateToTool(tool.route)}
                activeOpacity={0.7}
              >
                <View style={[styles.iconContainer, { borderColor: tool.color }]}>
                  <Ionicons name={tool.icon as any} size={32} color={tool.color} />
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
    backgroundColor: '#0F0F0F',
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
    color: '#A0A0A0',
  },
  selectorContainer: {
    paddingHorizontal: 24,
    marginBottom: 20,
  },
  selectorLabel: {
    fontSize: 14,
    color: '#A0A0A0',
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
    backgroundColor: '#1A1A1A',
    marginRight: 12,
    borderWidth: 1,
    borderColor: '#2A2A2A',
  },
  chipSelected: {
    backgroundColor: '#00C2C7',
    borderColor: '#00C2C7',
  },
  chipSelectedYT: {
    backgroundColor: '#3B82F6',
    borderColor: '#3B82F6',
  },
  chipText: {
    color: '#A0A0A0',
    fontSize: 14,
    fontWeight: '600',
  },
  chipTextSelected: {
    color: '#0F0F0F',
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
    backgroundColor: '#1A1A1A',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#2A2A2A',
  },
  iconContainer: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: '#0F0F0F',
    borderWidth: 2,
    borderColor: '#3B82F6',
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
  resumeCard: {
    margin: 16,
    marginTop: 8,
    padding: 20,
    backgroundColor: '#1A1A1A',
    borderRadius: 16,
    borderWidth: 2,
    borderColor: '#00C2C7',
  },
  resumeHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
    gap: 12,
  },
  resumeTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  resumeSubtitle: {
    fontSize: 14,
    color: '#A0A0A0',
    marginBottom: 16,
  },
  resumeButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  resumeButton: {
    flex: 1,
    backgroundColor: '#00C2C7',
    borderRadius: 12,
    padding: 14,
    alignItems: 'center',
  },
  resumeButtonText: {
    color: '#0F0F0F',
    fontSize: 16,
    fontWeight: 'bold',
  },
  clearButton: {
    flex: 1,
    backgroundColor: '#1A1A1A',
    borderRadius: 12,
    padding: 14,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#2A2A2A',
  },
  clearButtonText: {
    color: '#A0A0A0',
    fontSize: 16,
    fontWeight: '600',
  },
});