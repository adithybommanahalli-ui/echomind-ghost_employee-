"use client";

import { AppLayout } from "@/components/app-layout";
import { Bell, Lock, Users, Database, Palette, LogOut } from "lucide-react";
import { useState } from "react";

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState("general");

  const tabs = [
    { id: "general", label: "General", icon: Palette },
    { id: "notifications", label: "Notifications", icon: Bell },
    { id: "security", label: "Security", icon: Lock },
    { id: "team", label: "Team Management", icon: Users },
    { id: "integrations", label: "Integrations", icon: Database },
  ];

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-foreground mb-2">Settings</h1>
        <p className="text-muted-foreground">
          Manage your EchoMind account and preferences
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Tab Navigation */}
        <div className="lg:col-span-1">
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg backdrop-blur-sm overflow-hidden">
            <nav className="flex flex-col">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                const isActive = activeTab === tab.id;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center gap-3 px-4 py-4 border-b border-border transition-all duration-200 ${
                      isActive
                        ? "bg-primary/20 text-primary border-l-2 border-l-primary"
                        : "text-muted-foreground hover:bg-background"
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span className="font-medium text-sm">{tab.label}</span>
                  </button>
                );
              })}
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        <div className="lg:col-span-3 space-y-6">
          {/* General Settings */}
          {activeTab === "general" && (
            <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
              <h2 className="text-xl font-semibold text-foreground mb-6">
                General Settings
              </h2>
              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-foreground mb-2">
                    Display Name
                  </label>
                  <input
                    type="text"
                    defaultValue="Your Organization"
                    className="w-full px-4 py-2 bg-background border border-border rounded-lg text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-foreground mb-2">
                    Time Zone
                  </label>
                  <select className="w-full px-4 py-2 bg-background border border-border rounded-lg text-foreground focus:outline-none focus:ring-2 focus:ring-primary/50">
                    <option>UTC-8 (Pacific Time)</option>
                    <option>UTC-5 (Eastern Time)</option>
                    <option>UTC+0 (UTC)</option>
                    <option>UTC+1 (Central European)</option>
                  </select>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <label className="text-sm font-medium text-foreground">
                      Dark Mode
                    </label>
                    <p className="text-xs text-muted-foreground mt-1">
                      Currently enabled
                    </p>
                  </div>
                  <button className="px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors">
                    Enabled
                  </button>
                </div>
                <button className="w-full px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors font-medium">
                  Save Changes
                </button>
              </div>
            </div>
          )}

          {/* Notifications Settings */}
          {activeTab === "notifications" && (
            <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
              <h2 className="text-xl font-semibold text-foreground mb-6">
                Notification Preferences
              </h2>
              <div className="space-y-4">
                {[
                  {
                    title: "Critical Incidents",
                    description: "Receive alerts for critical severity incidents",
                  },
                  {
                    title: "High Priority Issues",
                    description: "Get notified about high priority incidents",
                  },
                  {
                    title: "Resolution Summaries",
                    description: "Daily digest of resolved incidents",
                  },
                  {
                    title: "Team Activity",
                    description: "Updates on team member actions",
                  },
                ].map((item) => (
                  <div
                    key={item.title}
                    className="flex items-center justify-between p-4 bg-background rounded-lg border border-border"
                  >
                    <div>
                      <p className="font-medium text-foreground">{item.title}</p>
                      <p className="text-xs text-muted-foreground">
                        {item.description}
                      </p>
                    </div>
                    <input
                      type="checkbox"
                      defaultChecked
                      className="w-5 h-5 rounded border-border"
                    />
                  </div>
                ))}
                <button className="w-full mt-6 px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors font-medium">
                  Save Preferences
                </button>
              </div>
            </div>
          )}

          {/* Security Settings */}
          {activeTab === "security" && (
            <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
              <h2 className="text-xl font-semibold text-foreground mb-6">
                Security Settings
              </h2>
              <div className="space-y-6">
                <div className="p-4 bg-background rounded-lg border border-border">
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-medium text-foreground">
                      Two-Factor Authentication
                    </h3>
                    <button className="px-3 py-1 text-xs bg-secondary text-secondary-foreground rounded hover:bg-secondary/90 transition-colors">
                      Enable
                    </button>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    Add an extra layer of security to your account
                  </p>
                </div>
                <div className="p-4 bg-background rounded-lg border border-border">
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-medium text-foreground">
                      Change Password
                    </h3>
                    <button className="px-3 py-1 text-xs bg-primary text-primary-foreground rounded hover:bg-primary/90 transition-colors">
                      Update
                    </button>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    Update your password regularly for security
                  </p>
                </div>
                <div className="p-4 bg-background rounded-lg border border-border">
                  <h3 className="font-medium text-foreground mb-3">
                    Active Sessions
                  </h3>
                  <div className="text-xs text-muted-foreground">
                    <p className="mb-2">Current device: Web Browser (macOS)</p>
                    <p className="mb-2">Last active: 2 minutes ago</p>
                    <button className="px-3 py-1 text-xs bg-destructive/20 text-destructive rounded hover:bg-destructive/30 transition-colors">
                      Sign out
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Team Management */}
          {activeTab === "team" && (
            <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
              <h2 className="text-xl font-semibold text-foreground mb-6">
                Team Management
              </h2>
              <div className="space-y-4">
                <div className="flex items-center justify-between p-4 bg-background rounded-lg border border-border">
                  <div>
                    <p className="font-medium text-foreground">Sarah Chen</p>
                    <p className="text-xs text-muted-foreground">
                      Site Reliability Engineer
                    </p>
                  </div>
                  <button className="px-3 py-1 text-xs text-muted-foreground hover:text-destructive transition-colors">
                    Remove
                  </button>
                </div>
                <div className="flex items-center justify-between p-4 bg-background rounded-lg border border-border">
                  <div>
                    <p className="font-medium text-foreground">Marcus Johnson</p>
                    <p className="text-xs text-muted-foreground">
                      Backend Engineer
                    </p>
                  </div>
                  <button className="px-3 py-1 text-xs text-muted-foreground hover:text-destructive transition-colors">
                    Remove
                  </button>
                </div>
                <button className="w-full mt-6 px-4 py-2 bg-secondary text-secondary-foreground rounded-lg hover:bg-secondary/90 transition-colors font-medium">
                  Invite Team Member
                </button>
              </div>
            </div>
          )}

          {/* Integrations */}
          {activeTab === "integrations" && (
            <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
              <h2 className="text-xl font-semibold text-foreground mb-6">
                Integrations
              </h2>
              <div className="space-y-4">
                {[
                  { name: "Slack", status: "connected" },
                  { name: "PagerDuty", status: "connected" },
                  { name: "Datadog", status: "disconnected" },
                ].map((integration) => (
                  <div
                    key={integration.name}
                    className="flex items-center justify-between p-4 bg-background rounded-lg border border-border"
                  >
                    <div>
                      <p className="font-medium text-foreground">
                        {integration.name}
                      </p>
                      <p
                        className={`text-xs ${
                          integration.status === "connected"
                            ? "text-green-400"
                            : "text-muted-foreground"
                        }`}
                      >
                        {integration.status === "connected"
                          ? "Connected"
                          : "Disconnected"}
                      </p>
                    </div>
                    <button
                      className={`px-3 py-1 text-xs rounded transition-colors ${
                        integration.status === "connected"
                          ? "bg-destructive/20 text-destructive hover:bg-destructive/30"
                          : "bg-primary text-primary-foreground hover:bg-primary/90"
                      }`}
                    >
                      {integration.status === "connected"
                        ? "Disconnect"
                        : "Connect"}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Sign Out Button */}
      <div className="mt-8 flex justify-center">
        <button className="flex items-center gap-2 px-6 py-3 text-destructive hover:bg-destructive/10 rounded-lg transition-colors font-medium">
          <LogOut className="w-5 h-5" />
          Sign Out
        </button>
      </div>
    </AppLayout>
  );
}
