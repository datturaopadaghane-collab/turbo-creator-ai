import { Stack } from 'expo-router';
import { StatusBar } from 'react-native';

export default function RootLayout() {
  return (
    <>
      <StatusBar barStyle="light-content" backgroundColor="#0a0a0a" />
      <Stack
        screenOptions={{
          headerStyle: {
            backgroundColor: '#0a0a0a',
          },
          headerTintColor: '#fff',
          headerTitleStyle: {
            fontWeight: 'bold',
          },
          headerBackTitle: 'Back',
          contentStyle: {
            backgroundColor: '#0a0a0a',
          },
        }}
      >
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="tools/content-ideas" options={{ title: 'Content Ideas' }} />
        <Stack.Screen name="tools/script-generator" options={{ title: 'Script Generator' }} />
        <Stack.Screen name="tools/caption-generator" options={{ title: 'Caption + Hashtags' }} />
        <Stack.Screen name="tools/thumbnail-generator" options={{ title: 'Thumbnail Ideas' }} />
        <Stack.Screen name="tools/hook-generator" options={{ title: 'Viral Hooks' }} />
        <Stack.Screen name="tools/trending-topics" options={{ title: 'Trending Topics' }} />
        <Stack.Screen name="tools/content-planner" options={{ title: 'Content Planner' }} />
        <Stack.Screen name="history/index" options={{ title: 'History' }} />
        <Stack.Screen name="saved/index" options={{ title: 'Saved Content' }} />
      </Stack>
    </>
  );
}