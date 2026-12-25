package me.qian2.encounters.api;

import org.bukkit.Location;
import org.bukkit.event.Cancellable;
import org.bukkit.event.Event;
import org.bukkit.event.HandlerList;

/** 奇遇要出現之前。取消就不會出現。Called before an encounter appears. Cancel it to stop it. */
public final class EncounterStartEvent extends Event implements Cancellable {
    private static final HandlerList HANDLERS = new HandlerList();
    private final Location location;
    private final String encounter, story;
    private boolean cancelled;

    public EncounterStartEvent(Location location, String encounter, String story) {
        this.location = location;
        this.encounter = encounter;
        this.story = story;
    }

    /** 中心點 The centre. */
    public Location getLocation() { return location.clone(); }

    /** 檔名，例如 camp。The file name, such as camp. */
    public String getEncounter() { return encounter; }

    /** 檔案裡 stories 底下的名字。The key under stories in that file. */
    public String getStory() { return story; }

    @Override public boolean isCancelled() { return cancelled; }
    @Override public void setCancelled(boolean cancel) { cancelled = cancel; }
    @Override public HandlerList getHandlers() { return HANDLERS; }
    public static HandlerList getHandlerList() { return HANDLERS; }
}
