import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import ChatPanel from '@/components/interview/ChatPanel';
import MessageInput from '@/components/interview/MessageInput';
import TimerBadge from '@/components/interview/TimerBadge';
import { useInterviewStore } from '@/store/interviewStore';
import { startSdeSession, sendSdeMessage, endSdeSession } from '@/api/sdeClient';
import { AlertTriangle } from 'lucide-react';

const SdeInterview = () => {
  const navigate = useNavigate();
  const {
    session,
    candidateProfile,
    addMessage,
    setEvaluation,
    setRoadmap,
    setElapsedSeconds,
    setSessionId,
    setIsEnded,
  } = useInterviewStore();

  const [isTyping, setIsTyping] = useState(false);
  const [showEndConfirm, setShowEndConfirm] = useState(false);
  const [currentTopic, setCurrentTopic] = useState('');
  const [currentSubtopic, setCurrentSubtopic] = useState('');

  useEffect(() => {
    if (session.sessionId) return;

    const init = async () => {
      const profile = candidateProfile;
      if (!profile?.resumeFile || !profile.sdeWeights) {
        navigate('/sde-onboarding');
        return;
      }

      const res = await startSdeSession(profile);
      setSessionId(res.sessionId);
      setCurrentTopic(res.topic);
      setCurrentSubtopic(res.subtopic);

      addMessage({
        id: crypto.randomUUID(),
        role: 'interviewer',
        content: res.firstQuestion,
        timestamp: Date.now(),
      });
    };

    init();
  }, []);

  useEffect(() => {
    if (session.isEnded) return;
    const interval = setInterval(() => {
      setElapsedSeconds(session.elapsedSeconds + 1);
    }, 1000);
    return () => clearInterval(interval);
  }, [session.elapsedSeconds, session.isEnded]);

  const handleEnd = useCallback(async () => {
    if (!session.sessionId) return;
    setIsEnded(true);
    const res = await endSdeSession(session.sessionId);
    setEvaluation(res.evaluation);
    setRoadmap(res.roadmap);
    navigate('/results');
  }, [session.sessionId]);

  const handleSend = useCallback(
    async (text: string) => {
      if (!session.sessionId) return;

      addMessage({
        id: crypto.randomUUID(),
        role: 'user',
        content: text,
        timestamp: Date.now(),
      });

      setIsTyping(true);
      try {
        const res = await sendSdeMessage(session.sessionId, text);
        addMessage({
          id: crypto.randomUUID(),
          role: 'interviewer',
          content: res.reply,
          timestamp: Date.now(),
        });
        if (res.topic) setCurrentTopic(res.topic);
        if (res.subtopic) setCurrentSubtopic(res.subtopic);
        if (res.shouldEnd) handleEnd();
      } finally {
        setIsTyping(false);
      }
    },
    [session.sessionId, handleEnd]
  );

  return (
    <div className="flex h-screen flex-col bg-background">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold text-foreground">SDE Interview</h2>
          {(currentTopic || currentSubtopic) && (
            <p className="text-xs text-muted-foreground">
              {currentTopic}
              {currentSubtopic ? ` · ${currentSubtopic}` : ''}
            </p>
          )}
        </div>
        <TimerBadge seconds={session.elapsedSeconds} />
      </div>

      <ChatPanel messages={session.messages} isTyping={isTyping} />
      <MessageInput onSend={handleSend} disabled={isTyping || session.isEnded} />

      <div className="fixed top-4 right-4 z-50">
        {!showEndConfirm ? (
          <Button
            variant="outline"
            className="border-destructive/50 text-destructive hover:bg-destructive/10"
            onClick={() => setShowEndConfirm(true)}
          >
            End Interview
          </Button>
        ) : (
          <div className="space-y-2 rounded-md border border-destructive/30 bg-background p-3 shadow-lg">
            <div className="flex items-center gap-2 text-sm text-destructive">
              <AlertTriangle className="h-4 w-4" />
              End interview now?
            </div>
            <div className="flex gap-2">
              <Button size="sm" variant="destructive" className="flex-1" onClick={handleEnd}>
                Yes, end
              </Button>
              <Button size="sm" variant="ghost" className="flex-1" onClick={() => setShowEndConfirm(false)}>
                Cancel
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default SdeInterview;
